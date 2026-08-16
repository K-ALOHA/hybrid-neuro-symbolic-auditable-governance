"""
Neural Agent — regex / lightweight NLP extraction from finance requests.

Extracts amount, department, and vendor from natural language without an LLM API.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any

import spacy

from policy.facts import is_procurement_request, wrap_fact
from spacy.language import Language

# ---------------------------------------------------------------------------
# Knowledge bases
# ---------------------------------------------------------------------------
DEPARTMENT_ALIASES: dict[str, str] = {
    "marketing": "Marketing",
    "sales": "Sales",
    "engineering": "Engineering",
    "finance": "Finance",
    "financial": "Finance",
    "hr": "Human Resources",
    "human resources": "Human Resources",
    "legal": "Legal",
    "operations": "Operations",
    "ops": "Operations",
    "it": "Information Technology",
    "information technology": "Information Technology",
    "procurement": "Procurement",
    "treasury": "Treasury",
    "payroll": "Payroll",
    "r&d": "Research & Development",
    "research": "Research & Development",
    "admin": "Administration",
    "administration": "Administration",
}

MULTIPLIERS: dict[str, float] = {
    "lakh": 100_000,
    "lac": 100_000,
    "crore": 10_000_000,
    "cr": 10_000_000,
    "k": 1_000,
    "thousand": 1_000,
    "m": 1_000_000,
    "million": 1_000_000,
    "b": 1_000_000_000,
    "billion": 1_000_000_000,
}

DEPT_PATTERN = "|".join(re.escape(k) for k in sorted(DEPARTMENT_ALIASES, key=len, reverse=True))

VENDOR_STOPWORDS = frozenset(
    {
        "approve",
        "approval",
        "authorized",
        "authorize",
        "payment",
        "pay",
        "expense",
        "expenses",
        "invoice",
        "disbursement",
        "reimbursement",
        "processing",
        "urgent",
        "immediate",
        "q1",
        "q2",
        "q3",
        "q4",
        "fy",
        "budget",
        "vendor",
        "supplier",
        "for",
        "from",
        "to",
        "team",
        "the",
    }
)

# ₹6 lakh | $425,000 | 6 lakh | INR 6 lac | Rs. 1.5 crore
_AMOUNT_PATTERNS: list[re.Pattern[str]] = [
    re.compile(
        r"(?:₹|rs\.?|inr|\$|usd|€|£)\s*"
        r"([\d,]+(?:\.\d+)?)\s*"
        r"(lakh|lac|crore|cr|k|thousand|million|m|b|billion)?",
        re.IGNORECASE,
    ),
    re.compile(
        r"\b([\d,]+(?:\.\d+)?)\s*"
        r"(lakh|lac|crore|cr|k|thousand|million|m|b|billion)\b",
        re.IGNORECASE,
    ),
    re.compile(
        r"\b(?:amount|total|sum|worth|of)\s*[:\-]?\s*"
        r"(?:₹|rs\.?|inr|\$|usd)?\s*"
        r"([\d,]+(?:\.\d+)?)\s*"
        r"(lakh|lac|crore|cr|k|thousand|million|m|b|billion)?",
        re.IGNORECASE,
    ),
    re.compile(
        r"(?:₹|\$|€|£)\s*([\d,]+(?:\.\d+)?)\b",
        re.IGNORECASE,
    ),
    re.compile(r"\b([\d]{1,3}(?:,\d{3})+(?:\.\d+)?)\b"),
    re.compile(r"\b([\d]{4,}(?:\.\d+)?)\b"),
]

_VENDOR_SUFFIX = (
    r"(?:Inc\.?|LLC|Ltd\.?|Corp\.?|Media|Supplies|Global|Technologies|Consulting|Partners)"
)
_VENDOR_PATTERNS: list[re.Pattern[str]] = [
    re.compile(
        r"\b(?:pay(?:able)?\s+to|payment\s+(?:of\s+.+?\s+)?to|vendor|supplier)\s+"
        r"([A-Z][\w&.'-]+(?:\s+[A-Z][\w&.'-]+){0,4})"
        r"(?=\s+for\s+(?:q[1-4]|fy|procurement|marketing|the\s)|[,.;]|$)",
        re.IGNORECASE,
    ),
    re.compile(
        rf"\bto\s+([A-Z][\w&.'-]+(?:\s+[A-Z][\w&.'-]+){{0,4}})(?=\s+{_VENDOR_SUFFIX}\b|[,.;]|$)",
        re.IGNORECASE,
    ),
    re.compile(
        r"\bto\s+([A-Z][\w&.'-]+(?:\s+[A-Z][\w&.'-]+){0,4})"
        r"(?=\s+for\s+(?:q[1-4]|procurement)|[,.;]|$)",
        re.IGNORECASE,
    ),
    re.compile(
        r"\bfor\s+([A-Z][\w&.'-]+(?:\s+[A-Z][\w&.'-]+){0,3}(?:\s+" + _VENDOR_SUFFIX + r")?)\b",
        re.IGNORECASE,
    ),
    re.compile(rf"\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+){{1,3}})\s+{_VENDOR_SUFFIX}\b"),
]


@dataclass
class ExtractionResult:
    """Structured fields extracted from a finance request."""

    amount: int | None = None
    department: str | None = None
    vendor: str | None = None
    raw_text: str = ""
    confidence: float = 0.0
    method_notes: list[str] = field(default_factory=list)
    entities: list[dict[str, str]] = field(default_factory=list)
    extraction_method: str = "regex_fallback"
    explanation: str = ""
    input_quality: str = "VALID"
    quality_flags: list[str] = field(default_factory=list)

    procurement_item: str | None = None
    quantity: int | None = None
    currency: str = "INR"
    entity: str | None = None
    gem_availability: bool | None = None
    urgency: bool | None = None
    emergency_status: bool | None = None
    proprietary_status: bool | None = None
    standardisation_requirement: bool | None = None
    related_procurement: str | None = None
    procurement_history: str | None = None
    supplier_debarment_status: str | None = None
    approval_authority: str | None = None
    evidence_references: list[str] = field(default_factory=list)
    procurement_facts: dict[str, Any] = field(default_factory=dict)

    def to_json(self) -> dict[str, Any]:
        """Core schema consumed by downstream agents."""
        base = {
            "amount": self.amount if self.amount is not None else 0,
            "department": self.department or "Unknown",
            "vendor": self.vendor or "Unknown",
        }
        if self.procurement_facts:
            base["facts"] = self.procurement_facts
        return base

    def completeness(self) -> float:
        hits = sum(
            1
            for v in (self.amount, self.department, self.vendor)
            if v is not None and v != "Unknown"
        )
        return hits / 3.0


def _parse_numeric(base: str) -> float:
    return float(base.replace(",", ""))


def _apply_multiplier(value: float, unit: str | None) -> float:
    if not unit:
        return value
    key = unit.lower().strip()
    mult = MULTIPLIERS.get(key)
    return value * mult if mult else value


def extract_amount(text: str) -> tuple[int | None, str | None]:
    """Return (amount in base currency units, note describing match)."""
    best: float = 0.0
    note: str | None = None

    for pattern in _AMOUNT_PATTERNS:
        for match in pattern.finditer(text):
            groups = match.groups()
            base_str = groups[0]
            unit = groups[1] if len(groups) > 1 else None
            try:
                value = _apply_multiplier(_parse_numeric(base_str), unit)
            except ValueError:
                continue
            if value > best:
                best = value
                unit_label = f" × {unit}" if unit else ""
                note = f"Matched '{match.group(0).strip()}'{unit_label}"

    if best <= 0:
        return None, None
    return int(round(best)), note


def extract_department(text: str) -> tuple[str | None, str | None]:
    """Infer department from keywords and phrasing."""
    text_l = text.lower()

    # "marketing expense", "for the marketing department"
    contextual = re.search(
        rf"\b({DEPT_PATTERN})\b(?:\s+(?:department|dept|team|division|unit|expense|expenses|budget|spend|costs?))?",
        text_l,
    )
    if contextual:
        key = contextual.group(1).lower()
        return DEPARTMENT_ALIASES.get(key, key.title()), f"Keyword '{contextual.group(1)}'"

    # bare mention: "… marketing …"
    for alias, canonical in sorted(DEPARTMENT_ALIASES.items(), key=lambda x: -len(x[0])):
        if re.search(rf"\b{re.escape(alias)}\b", text_l):
            return canonical, f"Alias '{alias}'"

    return None, None


def _vendor_score(name: str) -> int:
    score = len(name)
    if re.search(
        r"\b(Media|Supplies|Global|Consulting|Inc|LLC|Ltd|Corp|Technologies|Partners)\b",
        name,
        re.I,
    ):
        score += 25
    if re.search(r"\b(team|department|division|engineering|marketing|payroll)\b", name, re.I):
        score -= 20
    return score


def _clean_vendor_candidate(candidate: str) -> str | None:
    phrase = candidate.strip().strip(".,;:-")
    if not phrase or len(phrase) < 2:
        return None

    # "Engineering team to John Smith Consulting" → keep payee after last "to"
    if re.search(r"\s+to\s+", phrase, re.I):
        phrase = re.split(r"\s+to\s+", phrase, flags=re.I)[-1].strip()
    # "Acme Global Supplies for Q2" → drop trailing clause
    if re.search(r"\s+for\s+", phrase, re.I):
        phrase = re.split(r"\s+for\s+", phrase, maxsplit=1, flags=re.I)[0].strip()

    tokens = phrase.split()
    while tokens and tokens[0].lower() in VENDOR_STOPWORDS | set(DEPARTMENT_ALIASES):
        tokens.pop(0)
    while tokens and tokens[-1].lower() in VENDOR_STOPWORDS:
        tokens.pop()

    if not tokens:
        return None

    cleaned = " ".join(tokens)
    # Reject if entire phrase is a department name
    if cleaned.lower() in DEPARTMENT_ALIASES:
        return None
    if all(t.lower() in DEPARTMENT_ALIASES for t in tokens):
        return None

    # Title-case words that look like names
    parts = []
    for t in tokens:
        if t.isupper() and len(t) <= 4:
            parts.append(t)
        elif t[:1].isupper():
            parts.append(t)
        else:
            parts.append(t.capitalize())
    return " ".join(parts)


def extract_vendor(text: str, department: str | None) -> tuple[str | None, str | None]:
    """Extract vendor / payee proper-noun phrase."""
    dept_keys = {k.lower() for k, v in DEPARTMENT_ALIASES.items() if department and v == department}
    if department:
        dept_keys.add(department.lower())

    candidates: list[tuple[str, str]] = []

    for pattern in _VENDOR_PATTERNS:
        for match in pattern.finditer(text):
            raw = match.group(1)
            cleaned = _clean_vendor_candidate(raw)
            if not cleaned:
                continue
            if cleaned.lower() in dept_keys:
                continue
            if any(w.lower() in dept_keys for w in cleaned.split()):
                continue
            candidates.append((cleaned, f"Pattern '{match.group(0).strip()[:40]}'"))

    if candidates:
        best = max(candidates, key=lambda c: _vendor_score(c[0]))
        return best

    return None, None


def _extract_with_regex(text: str) -> tuple[dict[str, Any], list[str]]:
    """Regex fallback pipeline."""
    notes: list[str] = []
    amount, amount_note = extract_amount(text)
    if amount_note:
        notes.append(f"regex amount: {amount_note}")

    department, dept_note = extract_department(text)
    if dept_note:
        notes.append(f"regex department: {dept_note}")

    vendor, vendor_note = extract_vendor(text, department)
    if vendor_note:
        notes.append(f"regex vendor: {vendor_note}")
    return {"amount": amount, "department": department, "vendor": vendor}, notes


def _extract_with_spacy(text: str, nlp: Language) -> tuple[dict[str, Any], list[dict[str, str]], list[str]]:
    """spaCy-first extraction using MONEY/ORG entities + department cues."""
    doc = nlp(text)
    entities: list[dict[str, str]] = []
    notes: list[str] = []

    org_candidates: list[str] = []
    money_candidates: list[tuple[int, str]] = []
    dept: str | None = None

    for ent in doc.ents:
        entities.append({"text": ent.text, "label": ent.label_})
        if ent.label_ == "ORG":
            cleaned = _clean_vendor_candidate(ent.text)
            if cleaned:
                org_candidates.append(cleaned)
        elif ent.label_ == "MONEY":
            parsed_amount, amount_note = extract_amount(ent.text)
            if parsed_amount:
                money_candidates.append((parsed_amount, ent.text))
                notes.append(f"spacy MONEY '{ent.text}' -> ₹{parsed_amount:,}")

    # Department from keyword map is still strongest signal for this domain.
    dept, dept_note = extract_department(text)
    if dept_note:
        notes.append(f"department keyword: {dept_note}")

    amount = max(money_candidates, key=lambda x: x[0])[0] if money_candidates else None
    if amount:
        notes.append("amount selected from spaCy MONEY entities")

    vendor: str | None = None
    if org_candidates:
        vendor = max(org_candidates, key=_vendor_score)
        notes.append(f"vendor selected from spaCy ORG '{vendor}'")

    return {"amount": amount, "department": dept, "vendor": vendor}, entities, notes


def extract_procurement_facts(text: str, base: dict[str, Any]) -> dict[str, Any]:
    """Extract procurement-specific facts with confidence and source spans."""
    text_l = text.lower()
    facts: dict[str, Any] = {}

    def span_for(pattern: str) -> str | None:
        m = re.search(pattern, text, re.I)
        return m.group(0) if m else None

    if is_procurement_request(text):
        explicit_entity = bool(
            re.search(
                r"\b(?:central government|government|ministry|psu|autonomous body|autonomous bodies|public sector undertaking)\b",
                text_l,
            )
        )
        if not explicit_entity:
            facts["entity"] = wrap_fact("central_government", confidence=0.8, extraction_method="default")
        facts["procurement_type"] = wrap_fact("goods", confidence=0.9, extraction_method="default")

    # procurement item
    item_m = re.search(
        r"(?:procure|purchase|buy|supply of|requirement for)\s+([a-z0-9\s\-/]{3,40}?)"
        r"(?:\s+(?:worth|valued|amount|for|through|via|from)|[,.;]|$)",
        text_l,
    )
    item_val = item_m.group(1).strip().title() if item_m else None
    facts["procurement_item"] = wrap_fact(
        item_val, confidence=0.7 if item_val else 0.0,
        extraction_method="regex", source_span=span_for(r"procure|purchase|buy"),
    )

    facts["amount"] = wrap_fact(
        base.get("amount") or None,
        confidence=0.85 if base.get("amount") else 0.0,
        extraction_method=base.get("extraction_method", "regex"),
    )
    facts["currency"] = wrap_fact("INR", confidence=1.0, extraction_method="default")
    facts["vendor"] = wrap_fact(
        base.get("vendor") if base.get("vendor") != "Unknown" else None,
        confidence=0.75 if base.get("vendor") not in (None, "Unknown") else 0.0,
        extraction_method="regex",
    )
    if "entity" not in facts:
        facts["entity"] = wrap_fact(
            base.get("department") if base.get("department") not in (None, "Unknown") else None,
            confidence=0.7 if base.get("department") not in (None, "Unknown") else 0.0,
            extraction_method="keyword",
        )

    gem_avail: bool | None = None
    negative_gem_patterns = [
        r"\bnot\s+on\s+gem\b",
        r"\bnot\s+available\s+(?:on|through|via)?\s*gem\b",
        r"\b(?:outside|off|non[- ]?gem|not\s+through)\s+gem\b",
        r"\b(?:not\s+available|unavailable|not\s+found)\s+(?:on|through|via)?\s*(?:government\s+e[- ]?marketplace|gem)\b",
    ]
    positive_gem_patterns = [
        r"\bavailable\s+(?:on|through|via)\s+gem\b",
        r"\bthrough\s+gem\b",
        r"\bvia\s+gem\b",
        r"\bon\s+gem\b",
        r"\b(?:gem\s+portal|government\s+e[- ]?marketplace)\b",
    ]
    if any(re.search(pattern, text_l) for pattern in negative_gem_patterns):
        gem_avail = False
    elif any(re.search(pattern, text_l) for pattern in positive_gem_patterns):
        gem_avail = True
    elif re.search(r"\b(gem|government e[- ]?marketplace)\b", text_l):
        gem_avail = None
    facts["gem_availability"] = wrap_fact(
        gem_avail, confidence=0.8 if gem_avail is not None else 0.0,
        extraction_method="regex", source_span=span_for(r"gem"),
    )

    facts["urgency"] = wrap_fact(
        bool(re.search(r"\b(urgent|asap|immediate|rush)\b", text_l)),
        confidence=0.85 if re.search(r"\b(urgent|asap|immediate)\b", text_l) else 0.3,
        extraction_method="regex",
    )
    facts["emergency_status"] = wrap_fact(
        bool(re.search(r"\b(emergency|disaster|contingency)\b", text_l)),
        confidence=0.9 if re.search(r"\bemergency\b", text_l) else 0.2,
        extraction_method="regex",
    )
    facts["proprietary_status"] = wrap_fact(
        bool(re.search(r"\b(proprietary|sole[- ]source|single[- ]source|oem\s+only|oem-only|oem)\b", text_l)),
        confidence=0.85 if re.search(r"\b(proprietary|sole[- ]source|single[- ]source|oem\s+only|oem-only|oem)\b", text_l) else 0.2,
        extraction_method="regex",
    )
    facts["standardisation_requirement"] = wrap_fact(
        bool(re.search(r"\b(standard|standardised|standardized|isi|bis)\b", text_l)),
        confidence=0.7 if re.search(r"\bstandard", text_l) else 0.2,
        extraction_method="regex",
    )

    related = None
    if re.search(r"\b(related procurement|split|earlier purchase|previous order)\b", text_l):
        related = "present"
    facts["related_procurement_present"] = wrap_fact(
        related == "present",
        confidence=0.75 if related else 0.2,
        extraction_method="regex",
    )
    facts["related_procurement"] = wrap_fact(related, confidence=0.7 if related else 0.0, extraction_method="regex")

    hist_m = re.search(r"(procurement history|past purchases|earlier requisitions)[:\s]+([^.;\n]+)", text_l)
    facts["procurement_history"] = wrap_fact(
        hist_m.group(2).strip() if hist_m else None,
        confidence=0.65 if hist_m else 0.0,
        extraction_method="regex",
    )

    debarred = bool(re.search(r"\b(debarred|blacklist|blocked vendor|suspended supplier)\b", text_l))
    facts["supplier_debarment_status"] = wrap_fact(
        "debarred" if debarred else ("clear" if re.search(r"\b(approved vendor|registered supplier)\b", text_l) else None),
        confidence=0.85 if debarred else 0.3,
        extraction_method="regex",
    )

    auth_m = re.search(r"(?:approved by|authority|sanctioned by)\s+([A-Za-z\s]{3,30})", text, re.I)
    facts["approval_authority"] = wrap_fact(
        auth_m.group(1).strip() if auth_m else None,
        confidence=0.7 if auth_m else 0.0,
        extraction_method="regex",
    )

    route = None
    explicit_route_patterns = [
        (re.search(r"\bthrough gem\b|\bvia gem\b|\bgem portal\b", text_l), "gem"),
        (re.search(r"\bdirect purchase\b|\bwithout quotation\b", text_l), "direct_purchase"),
        (re.search(r"\bpurchase committee\b", text_l), "purchase_committee"),
        (re.search(r"\bopen tender\b", text_l), "open_tender"),
        (re.search(r"\blimited tender\b|\blte\b", text_l), "limited_tender"),
        (re.search(r"\bsingle tender\b|\bpac\b", text_l), "single_tender"),
    ]
    for match, candidate in explicit_route_patterns:
        if match:
            route = candidate
            break

    if route is None:
        above_direct_purchase_ceiling = re.search(
            r"\b(?:above|beyond|over)\s+(?:the\s+)?(?:direct[- ]purchase|direct[- ]purchase\s+ceiling)\b",
            text_l,
        )
        if above_direct_purchase_ceiling:
            route = None

    facts["procurement_route"] = wrap_fact(route, confidence=0.8 if route else 0.0, extraction_method="regex")

    tender_mode = None
    if route == "open_tender":
        tender_mode = "open"
    elif route == "limited_tender":
        tender_mode = "limited"
    elif route == "single_tender":
        tender_mode = "single"
    elif re.search(r"\blimited tender\b|\blte\b", text_l):
        tender_mode = "limited"
    elif re.search(r"\bsingle tender\b|\bpac\b", text_l):
        tender_mode = "single"
    elif re.search(r"\bopen tender\b", text_l):
        tender_mode = "open"
    facts["tender_mode"] = wrap_fact(tender_mode, confidence=0.75 if tender_mode else 0.0, extraction_method="inferred")

    bidder_m = re.search(r"(\d+)\s+(?:participating\s+)?bidders?", text_l)
    facts["bidder_count"] = wrap_fact(
        int(bidder_m.group(1)) if bidder_m else None,
        confidence=0.8 if bidder_m else 0.0,
        extraction_method="regex",
    )

    facts["gem_exception_valid"] = wrap_fact(
        bool(re.search(r"\b(gemar|pts|gem unavailability|outside gem approval|exception)\b", text_l)),
        confidence=0.75 if re.search(r"\b(gemar|pts|exception)\b", text_l) else 0.2,
        extraction_method="regex",
    )
    facts["outside_gem_evidence"] = wrap_fact(
        bool(re.search(r"\b(gemar|pts certificate|outside gem evidence)\b", text_l)),
        confidence=0.8 if re.search(r"\b(gemar|pts)\b", text_l) else 0.2,
        extraction_method="regex",
    )
    facts["purchase_committee_formed"] = wrap_fact(
        bool(re.search(r"\b(committee\s+formed|pc\s+constituted|purchase\s+committee|committee\s+constituted)\b", text_l)),
        confidence=0.75 if re.search(r"\bpurchase\s+committee\b", text_l) else 0.2,
        extraction_method="regex",
    )
    facts["purchase_committee_approval"] = wrap_fact(
        bool(re.search(r"\b(pc\s+approved|committee\s+approved|purchase\s+committee\s+approved|minutes\s+approved)\b", text_l)),
        confidence=0.7 if re.search(r"\bapproved\b", text_l) else 0.2,
        extraction_method="regex",
    )
    facts["single_source_justification"] = wrap_fact(
        bool(re.search(r"\b(sole[- ]source\s+justification|single[- ]source\s+justification|proprietary\s+certificate|sole\s+source\s+justification|single\s+source\s+justification)\b", text_l)),
        confidence=0.75 if re.search(r"\bjustification\b", text_l) else 0.2,
        extraction_method="regex",
    )
    facts["e_publish_done"] = wrap_fact(
        bool(re.search(r"\b(e-?published|cppp|central public procurement portal)\b", text_l)),
        confidence=0.8 if re.search(r"\be-?publish", text_l) else 0.2,
        extraction_method="regex",
    )
    facts["e_procurement_used"] = wrap_fact(
        bool(re.search(r"\b(e-?procurement|nic portal|eprocurement)\b", text_l)),
        confidence=0.8 if re.search(r"\be-?procurement\b", text_l) else 0.2,
        extraction_method="regex",
    )
    facts["splitting_intent_indicator"] = wrap_fact(
        bool(re.search(r"\b(split|fragment|avoid tender|circumvent|bypass threshold)\b", text_l)),
        confidence=0.85 if re.search(r"\b(split|circumvent|bypass)\b", text_l) else 0.2,
        extraction_method="regex",
    )

    combined_m = re.search(r"combined (?:value|amount)[:\s]+(?:₹|rs\.?)?\s*([\d,]+)", text_l)
    if combined_m:
        combined_val = int(combined_m.group(1).replace(",", ""))
        facts["effective_combined_value"] = wrap_fact(combined_val, confidence=0.85, extraction_method="regex")
    else:
        facts["effective_combined_value"] = wrap_fact(None, confidence=0.0, extraction_method="regex")

    qty_m = re.search(r"(\d+)\s+(?:units|nos|pieces|qty|quantity)", text_l)
    facts["quantity"] = wrap_fact(
        int(qty_m.group(1)) if qty_m else None,
        confidence=0.75 if qty_m else 0.0,
        extraction_method="regex",
    )

    evidence_refs = re.findall(
        r"(?:ref(?:erence)?|certificate|order no\.?|approval no\.?)[:\s#]+([A-Z0-9\-/]+)",
        text,
        re.I,
    )
    facts["evidence_references"] = wrap_fact(
        evidence_refs if evidence_refs else None,
        confidence=0.7 if evidence_refs else 0.0,
        extraction_method="regex",
    )

    return facts


def extract(text: str, nlp: Language | None = None) -> ExtractionResult:
    """Run hybrid Neural Agent extraction on natural language input."""
    text = text.strip()
    notes: list[str] = []
    entities: list[dict[str, str]] = []
    quality_flags: list[str] = []

    regex_values, regex_notes = _extract_with_regex(text)
    notes.extend(regex_notes)

    spacy_values: dict[str, Any] = {"amount": None, "department": None, "vendor": None}
    method = "regex_fallback"
    if nlp is not None:
        spacy_values, entities, spacy_notes = _extract_with_spacy(text, nlp)
        notes.extend(spacy_notes)
        method = "spacy_en_core_web_sm + regex_fallback"
    else:
        notes.append("spaCy model unavailable; used regex fallback only")

    amount = spacy_values.get("amount") or regex_values.get("amount")
    department = spacy_values.get("department") or regex_values.get("department")
    vendor = spacy_values.get("vendor") or regex_values.get("vendor")

    used_spacy = nlp is not None and any(spacy_values.get(k) is not None for k in ("amount", "vendor", "department"))
    used_regex_fallback = any(
        (spacy_values.get(k) is None and regex_values.get(k) is not None)
        for k in ("amount", "vendor", "department")
    )
    if used_spacy and used_regex_fallback:
        method = "spacy_primary + regex_fallback"
    elif used_spacy:
        method = "spacy_primary"
    else:
        method = "regex_fallback"

    completeness = sum(
        1 for v in (amount, department, vendor) if v is not None
    ) / 3.0
    # Confidence improves when spaCy contributes entities directly.
    confidence_base = 0.48 + 0.35 * completeness
    confidence_bonus = 0.08 if used_spacy else 0.0
    confidence_penalty = -0.03 if used_regex_fallback and not used_spacy else 0.0
    confidence = round(max(0.0, min(0.98, confidence_base + confidence_bonus + confidence_penalty)), 3)

    # Request-quality classifier for governance realism.
    token_count = len(re.findall(r"\b\w+\b", text))
    alpha_count = len(re.findall(r"[A-Za-z]", text))
    input_quality = "VALID"
    if not text or token_count < 3 or alpha_count < 4:
        input_quality = "MALFORMED"
        quality_flags.append("insufficient_semantic_content")
    elif amount in (None, 0) or department in (None, "Unknown") or vendor in (None, "Unknown"):
        input_quality = "AMBIGUOUS"
        quality_flags.append("incomplete_structured_fields")

    explanation = (
        "spaCy entity extraction (MONEY/ORG) used as primary signal with regex fallback for missed fields."
        if nlp is not None
        else "Regex-only extraction used because spaCy model is not available in runtime."
    )

    base_payload = {
        "amount": amount,
        "department": department,
        "vendor": vendor,
        "extraction_method": method,
    }
    procurement_facts: dict[str, Any] = {}
    if is_procurement_request(text):
        procurement_facts = extract_procurement_facts(text, base_payload)

    return ExtractionResult(
        amount=amount,
        department=department,
        vendor=vendor,
        raw_text=text,
        confidence=confidence,
        method_notes=notes,
        entities=entities,
        extraction_method=method,
        explanation=explanation,
        input_quality=input_quality,
        quality_flags=quality_flags,
        procurement_facts=procurement_facts,
    )


class NeuralAgent:
    """Neural Agent facade for the governance pipeline."""

    def __init__(self) -> None:
        self._nlp = self._load_spacy_model()

    @staticmethod
    def _load_spacy_model() -> Language | None:
        try:
            return spacy.load("en_core_web_sm")
        except Exception:
            return None

    def process(self, text: str) -> dict[str, Any]:
        result = extract(text, self._nlp)
        payload = result.to_json()
        domain = "procurement" if is_procurement_request(text) else "enterprise_finance"
        out = {
            **payload,
            "extraction": payload,
            "confidence": result.confidence,
            "completeness": round(result.completeness(), 2),
            "method": result.extraction_method,
            "method_notes": result.method_notes,
            "entities": result.entities,
            "explanation": result.explanation,
            "input_quality": result.input_quality,
            "quality_flags": result.quality_flags,
            "model": "en_core_web_sm" if self._nlp is not None else "unavailable",
            "embedding_dims": 768,
            "domain": domain,
            "recommendation": (
                "proceed_with_controls" if result.confidence >= 0.7 else "escalate_review"
            ),
            "rationale": (
                "Hybrid NLP pipeline: spaCy NER for MONEY/ORG entities, "
                "department keyword mapping, regex fallback, and procurement fact extraction."
            ),
        }
        if result.procurement_facts:
            out["facts"] = result.procurement_facts
            out["extraction"]["facts"] = result.procurement_facts
        return out


def format_amount_display(amount: int | None, currency_hint: str = "₹") -> str:
    if amount is None or amount == 0:
        return "—"
    if amount >= 100_000:
        lakhs = amount / 100_000
        if lakhs == int(lakhs):
            return f"{currency_hint}{int(lakhs):,} lakh ({amount:,})"
    return f"{currency_hint}{amount:,}"


def render_extraction_html(data: dict[str, Any]) -> str:
    """HTML snippet for the Streamlit neural extraction panel."""
    amount = data.get("amount") or 0
    department = data.get("department") or "Unknown"
    vendor = data.get("vendor") or "Unknown"
    confidence = data.get("confidence", 0)
    method = data.get("method", "unknown")
    entities = data.get("entities", [])
    input_quality = data.get("input_quality", "VALID")
    quality_flags = data.get("quality_flags", [])
    entity_html = (
        "".join(
            f'<span class="decision-trigger soft">{e.get("label", "?")}: {e.get("text", "")}</span>'
            for e in entities[:5]
        )
        if entities
        else '<span class="decision-trigger hard">No spaCy entities found</span>'
    )

    amt_display = f"₹{amount:,}" if amount else "—"
    dept_class = "" if department != "Unknown" else " unknown"
    vendor_class = "" if vendor != "Unknown" else " unknown"

    return f"""
    <div class="extraction-panel">
        <div class="extraction-header">
            <span class="extraction-title">Structured extraction</span>
            <span class="extraction-confidence">{confidence:.0%} confidence</span>
        </div>
        <div style="margin:0.35rem 0 0.55rem;">
            <span class="audit-status">Method: {method}</span>
            <span class="audit-status" style="margin-left:0.8rem;">Input: {input_quality}</span>
        </div>
        <div class="extraction-grid">
            <div class="extraction-tile amount">
                <span class="extraction-label">Amount</span>
                <span class="extraction-value">{amt_display}</span>
            </div>
            <div class="extraction-tile department{dept_class}">
                <span class="extraction-label">Department</span>
                <span class="extraction-value">{department}</span>
            </div>
            <div class="extraction-tile vendor{vendor_class}">
                <span class="extraction-label">Vendor</span>
                <span class="extraction-value">{vendor}</span>
            </div>
        </div>
        <div class="timeline-msg" style="margin-top:0.5rem;">Quality flags: {", ".join(quality_flags) if quality_flags else "none"}</div>
        <div class="decision-trigger-row" style="margin-top:0.6rem;">{entity_html}</div>
    </div>
    """
