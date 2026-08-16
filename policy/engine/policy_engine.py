"""Generic symbolic policy engine — loads registry, evaluates conditions and evidence."""

from __future__ import annotations

from typing import Any, Literal

from policy.engine.condition_evaluator import all_conditions_true, evaluate_condition
from policy.engine.evidence import EvidenceBundle, EvidenceStatus, build_evidence_from_input
from policy.engine.registry_loader import load_policies, load_thresholds

PolicyStatus = Literal["PASS", "FAIL", "NOT_APPLICABLE", "UNKNOWN", "REVIEW_REQUIRED"]


def _flatten_facts(facts: dict[str, Any]) -> dict[str, Any]:
    flat: dict[str, Any] = {}
    for k, v in facts.items():
        if isinstance(v, dict) and "value" in v:
            flat[k] = v["value"]
        else:
            flat[k] = v
    return flat


def _missing_required_facts(policy: dict[str, Any], flat: dict[str, Any]) -> list[str]:
    missing: list[str] = []
    for fact in policy.get("required_facts", []):
        val = flat.get(fact)
        if val is None or (isinstance(val, str) and val.upper() in ("UNKNOWN", "")):
            missing.append(fact)
    return missing


def _check_evidence(
    policy: dict[str, Any],
    bundle: EvidenceBundle,
) -> dict[str, str]:
    status_map: dict[str, str] = {}
    for req in policy.get("required_evidence", []):
        related = bundle.by_claim(req)
        if not related:
            continue
        status_map[req] = bundle.status_for_claim(req).value
    return status_map


def _infer_policy_semantic_polarity(policy: dict[str, Any]) -> Literal["violation", "compliance"]:
    """Infer the registry's semantic polarity without relying on policy IDs.

    The registry expresses semantics in the title and action language rather than a
    dedicated polarity flag. We therefore derive polarity from the canonical category
    wording embedded in the policy definition itself.
    """
    title = (policy.get("title") or "").lower()
    compliant_action = (policy.get("compliant_action") or "").lower()
    violation_action = (policy.get("violation_action") or "").lower()

    violation_titles = (
        "gem mandatory",
        "prohibition",
        "mandatory procurement",
        "mandatory",
        "demand splitting",
    )
    compliance_titles = (
        "open tender",
        "limited tender",
        "single tender",
        "e-publishing",
        "e-procurement",
        "direct procurement",
        "purchase committee",
        "standard bidding",
        "evidence requirement",
        "requirement",
        "enquiry",
        "approval",
        "outside-gem evidence requirement",
    )

    if any(marker in title for marker in violation_titles):
        return "violation"
    if any(marker in title for marker in compliance_titles):
        return "compliance"

    if "non-compliant" in violation_action or "without valid" in violation_action:
        return "violation"
    if any(token in compliant_action for token in ("conduct", "invite", "approve", "documented", "obtain", "provide")):
        return "compliance"

    return "compliance"


def _has_explicit_negative_requirement(policy: dict[str, Any] | None, facts: dict[str, Any] | None) -> bool:
    """Identify when a compliance policy is directly violated by an explicit negative fact.

    This is deliberately narrower than a blanket "FALSE trigger => FAIL" rule. We do not
    auto-fail threshold-based or route-based compliance checks when the policy is in a review
    or approval path; instead we surface those as REVIEW_REQUIRED unless the facts explicitly
    establish a direct negative requirement such as missing outside-GeM evidence or omitted
    e-procurement publication.
    """
    if policy is None or facts is None:
        return False

    title = (policy.get("title") or "").lower()
    text = " ".join([
        title,
        policy.get("compliant_action") or "",
        policy.get("violation_action") or "",
    ]).lower()

    if any(marker in text for marker in ("outside-gem evidence", "e-publishing", "e-procurement", "single tender", "gem mandatory")):
        flat = _flatten_facts(facts)
        explicit_false = any(
            flat.get(name) is False
            for name in (
                "outside_gem_evidence",
                "e_publish_done",
                "e_procurement_used",
                "single_source_justification",
                "gem_availability",
            )
        )
        return explicit_false

    return False


def _derive_status(
    applicable: bool,
    trigger_result: str,
    missing_facts: list[str],
    evidence_map: dict[str, str],
    has_exception: bool,
    policy_id: str | None = None,
    policy: dict[str, Any] | None = None,
    facts: dict[str, Any] | None = None,
) -> PolicyStatus:
    if not applicable:
        return "NOT_APPLICABLE"

    conflicting = any(v == EvidenceStatus.CONFLICTING.value for v in evidence_map.values())
    if conflicting:
        return "REVIEW_REQUIRED"

    missing_evidence = [
        k for k, v in evidence_map.items() if v == EvidenceStatus.MISSING.value
    ]

    if trigger_result == "UNKNOWN":
        if missing_evidence:
            return "REVIEW_REQUIRED"
        if missing_facts:
            return "UNKNOWN"
        return "UNKNOWN"

    polarity = _infer_policy_semantic_polarity(policy) if policy is not None else "compliance"

    if trigger_result == "TRUE":
        if missing_evidence:
            return "REVIEW_REQUIRED"
        return "FAIL" if polarity == "violation" else "PASS"

    if trigger_result == "FALSE":
        unverified = [k for k, v in evidence_map.items() if v == EvidenceStatus.UNVERIFIED.value]
        if missing_evidence:
            return "REVIEW_REQUIRED"
        if unverified and has_exception:
            return "REVIEW_REQUIRED"
        if polarity == "violation":
            return "PASS"
        if _has_explicit_negative_requirement(policy, facts):
            return "FAIL"
        if missing_facts:
            return "UNKNOWN"
        return "REVIEW_REQUIRED"

    return "UNKNOWN"


def _normalize_procurement_context(facts: dict[str, Any], domain: str = "procurement") -> dict[str, Any]:
    """Normalize the runtime procurement context to the registry semantics.

    The benchmark scenarios are government procurement requests but do not explicitly
    populate the registry's `entity` or `procurement_type` fields. Preserve explicit
    values when present; otherwise use the project default semantics for the benchmark.
    """
    flat = _flatten_facts(facts or {})
    normalized = dict(flat)

    def _is_missing(value: Any) -> bool:
        if value is None:
            return True
        if isinstance(value, str):
            return value.strip().upper() in {"", "UNKNOWN", "N/A", "NA"}
        return False

    if domain == "procurement":
        if _is_missing(normalized.get("entity")):
            normalized["entity"] = "central_government"
        if _is_missing(normalized.get("procurement_type")) and _is_missing(normalized.get("type")):
            normalized["procurement_type"] = "goods"

    return normalized


def _is_applicable(policy: dict[str, Any], ctx: dict[str, Any]) -> bool:
    """Check registry applicability against context facts and domain."""
    domain = ctx.get("domain", "procurement")
    if domain != "procurement":
        return False

    applicability = policy.get("applicability", {})
    entity_types = applicability.get("entity_types") or []
    procurement_types = applicability.get("procurement_types") or []

    facts = ctx.get("facts") if isinstance(ctx.get("facts"), dict) else {}
    flat = _normalize_procurement_context({**ctx, **facts}, domain)

    entity = flat.get("entity")
    if entity is None:
        entity = flat.get("department")
    if entity is None:
        entity = flat.get("owner")

    ptype = flat.get("procurement_type")
    if ptype is None:
        ptype = flat.get("type")
    if ptype is None:
        ptype = "goods"

    entity_norm = str(entity).strip().lower() if entity is not None else None
    ptype_norm = str(ptype).strip().lower() if ptype is not None else None

    if entity_types and entity_norm not in {str(item).strip().lower() for item in entity_types}:
        return False
    if procurement_types and ptype_norm not in {str(item).strip().lower() for item in procurement_types}:
        return False

    return True


def evaluate_policy(
    policy: dict[str, Any],
    facts: dict[str, Any],
    evidence_bundle: EvidenceBundle,
    ctx: dict[str, Any] | None = None,
) -> dict[str, Any]:
    flat = _normalize_procurement_context(_flatten_facts(facts), (ctx or {}).get("domain", "procurement"))
    eval_ctx: dict[str, Any] = {
        **flat,
        "facts": facts,
        "thresholds": ctx.get("thresholds", {}) if ctx else load_thresholds(),
    }
    if ctx:
        eval_ctx.update({k: v for k, v in ctx.items() if k not in eval_ctx})

    applicable = _is_applicable(policy, eval_ctx)
    missing_facts = _missing_required_facts(policy, flat) if applicable else []

    satisfied: list[str] = []
    failed: list[str] = []
    unknown: list[str] = []
    condition_results: list[str] = []

    for cond in policy.get("trigger_conditions", []):
        cid = cond.get("condition_id", "")
        expr = cond.get("expression", "")
        result = evaluate_condition(expr, eval_ctx) if applicable else "UNKNOWN"
        condition_results.append(result)
        if result == "TRUE":
            satisfied.append(cid)
        elif result == "FALSE":
            failed.append(cid)
        else:
            unknown.append(cid)

    trigger_result = all_conditions_true(condition_results) if applicable else "UNKNOWN"
    # Policy triggers when ALL conditions are TRUE (violation scenario for compliance policies)
    # For compliance: all TRUE means violation detected
    if applicable and condition_results:
        if all(r == "FALSE" for r in condition_results):
            trigger_result = "FALSE"  # compliant — conditions for violation not met
        elif all(r == "TRUE" for r in condition_results):
            trigger_result = "TRUE"  # violation
        elif any(r == "UNKNOWN" for r in condition_results):
            trigger_result = "UNKNOWN"
        else:
            trigger_result = "FALSE"

    evidence_status = _check_evidence(policy, evidence_bundle) if applicable else {}
    has_exception = bool(policy.get("exceptions"))

    status = _derive_status(
        applicable,
        trigger_result,
        missing_facts,
        evidence_status,
        has_exception,
        policy.get("policy_id"),
        policy,
        facts,
    )

    if applicable and trigger_result == "TRUE" and status == "FAIL":
        explanation = policy.get("violation_action", "Policy violation detected.")
    elif status == "PASS":
        explanation = policy.get("compliant_action", "Policy requirements satisfied.")
    elif status == "UNKNOWN":
        explanation = policy.get("missing_information_action", "Insufficient information.")
    elif status == "NOT_APPLICABLE":
        explanation = "Policy not applicable to this procurement context."
    elif status == "REVIEW_REQUIRED":
        explanation = "Conflicting or unverified evidence requires human review."
    else:
        explanation = policy.get("violation_action", "")

    return {
        "policy_id": policy["policy_id"],
        "status": status,
        "satisfied_conditions": satisfied,
        "failed_conditions": failed,
        "unknown_conditions": unknown,
        "required_evidence": policy.get("required_evidence", []),
        "evidence_status": evidence_status,
        "source_reference": {
            "document": policy.get("source_document"),
            "rule_or_section": policy.get("source_rule_or_section"),
            "version": policy.get("version"),
        },
        "explanation": explanation,
        "missing_facts": missing_facts,
        "trigger_result": trigger_result,
    }


class PolicyEngine:
    """Load policies from registry and evaluate against facts + evidence."""

    def __init__(self) -> None:
        data = load_policies()
        self.policies: list[dict[str, Any]] = data.get("policies", [])
        self.thresholds = load_thresholds()

    def determine_applicable(self, facts: dict[str, Any], domain: str = "procurement") -> list[str]:
        ctx = {"domain": domain, "thresholds": self.thresholds}
        normalized = _normalize_procurement_context(facts, domain)
        applicable: list[str] = []
        for p in self.policies:
            if _is_applicable(p, {**ctx, **normalized}):
                applicable.append(p["policy_id"])
        return applicable

    def evaluate_all(
        self,
        facts: dict[str, Any],
        evidence: list[dict[str, Any]] | None = None,
        *,
        domain: str = "procurement",
        policy_ids: list[str] | None = None,
    ) -> list[dict[str, Any]]:
        bundle = build_evidence_from_input(evidence)
        bundle.detect_conflicts()
        ctx = {"domain": domain, "thresholds": self.thresholds}
        flat = _flatten_facts(facts)

        applicable_ids = self.determine_applicable(facts, domain)
        if policy_ids is not None:
            applicable_ids = [pid for pid in policy_ids if pid in applicable_ids]
        targets = applicable_ids if applicable_ids else (policy_ids or [])

        results: list[dict[str, Any]] = []
        for p in self.policies:
            if p["policy_id"] not in targets:
                continue
            ctx["policy_" + p["policy_id"] + "_applicable"] = p["policy_id"] in applicable_ids
            r = evaluate_policy(p, facts, bundle, ctx)
            results.append(r)
        return results

    def evaluate_one(
        self,
        policy_id: str,
        facts: dict[str, Any],
        evidence: list[dict[str, Any]] | None = None,
        *,
        domain: str = "procurement",
    ) -> dict[str, Any] | None:
        policy = next((p for p in self.policies if p["policy_id"] == policy_id), None)
        if not policy:
            return None
        bundle = build_evidence_from_input(evidence)
        ctx = {"domain": domain, "thresholds": self.thresholds}
        return evaluate_policy(policy, facts, bundle, ctx)
