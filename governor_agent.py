"""
Governor Agent — symbolic enterprise governance + procurement policy validation.
"""

from __future__ import annotations

import re
import time
from dataclasses import dataclass, field
from typing import Any, Literal

from policy.engine.interaction_engine import InteractionEngine
from policy.facts import is_procurement_request, unwrap

RuleStatus = Literal["PASS", "FAIL"]
RuleSeverity = Literal["hard", "soft"]
VendorClass = Literal["APPROVED", "UNKNOWN", "BLOCKED"]
VendorRisk = Literal["LOW", "MEDIUM", "HIGH"]
GovernanceSeverity = Literal["INFO", "WARNING", "CRITICAL"]

CFO_APPROVAL_THRESHOLD = 500_000

# Hard failures block disbursement; soft failures require human escalation.
RULE_SEVERITY: dict[str, RuleSeverity] = {
    "RULE_BUDGET": "hard",
    "RULE_VENDOR": "soft",
    "RULE_CFO_APPROVAL": "soft",
}

# Demo enterprise ledger: remaining budget per department (INR)
DEPARTMENT_BUDGETS: dict[str, dict[str, int]] = {
    "Marketing": {"allocated": 2_000_000, "spent": 1_350_000},
    "Sales": {"allocated": 1_500_000, "spent": 900_000},
    "Engineering": {"allocated": 3_000_000, "spent": 2_100_000},
    "Finance": {"allocated": 1_000_000, "spent": 400_000},
    "Human Resources": {"allocated": 800_000, "spent": 520_000},
    "Procurement": {"allocated": 2_500_000, "spent": 2_050_000},
    "Payroll": {"allocated": 5_000_000, "spent": 4_200_000},
    "Operations": {"allocated": 1_200_000, "spent": 700_000},
    "Treasury": {"allocated": 4_000_000, "spent": 1_000_000},
    "Legal": {"allocated": 600_000, "spent": 180_000},
    "Administration": {"allocated": 500_000, "spent": 310_000},
    "Research & Development": {"allocated": 2_800_000, "spent": 1_900_000},
    "Information Technology": {"allocated": 1_800_000, "spent": 1_100_000},
}
DEFAULT_BUDGET = {"allocated": 1_000_000, "spent": 600_000}

APPROVED_VENDORS: frozenset[str] = frozenset(
    {
        "AdSpark Media",
        "Acme Global Supplies",
        "John Smith Consulting",
        "CloudNine Systems",
        "Vertex Logistics",
        "Pinnacle HR Solutions",
    }
)

BLOCKED_VENDORS: frozenset[str] = frozenset(
    {
        "Phantom Wire Transfers LLC",
        "Phantom Wire Transfers",
        "Shadow Holdings International",
        "Fraudulent Shell Corp",
        "Shell Gateway Partners",
    }
)


@dataclass
class RuleResult:
    rule_name: str
    status: RuleStatus
    reason: str
    rule_id: str = ""
    severity: RuleSeverity = "hard"
    risk_level: VendorRisk | Literal["LOW"] = "LOW"
    governance_status: str = "PASS"

    def to_dict(self) -> dict[str, str]:
        return {
            "rule_name": self.rule_name,
            "status": self.status,
            "reason": self.reason,
            "rule_id": self.rule_id,
            "severity": self.severity,
            "risk_level": self.risk_level,
            "governance_status": self.governance_status,
        }


@dataclass
class GovernanceVerdict:
    policy_ok: bool
    rules: list[RuleResult] = field(default_factory=list)
    violations: list[str] = field(default_factory=list)
    department: str = "Unknown"
    amount: int = 0
    vendor: str = "Unknown"
    remaining_budget: int = 0
    vendor_classification: str = "UNKNOWN"
    vendor_risk_level: str = "MEDIUM"
    vendor_reasoning: str = "Vendor not evaluated."
    governance_severity: GovernanceSeverity = "INFO"
    governance_risk: VendorRisk = "LOW"
    governance_score: int = 100
    governance_recommendation: str = "Approve"
    policy_violation_summary: list[str] = field(default_factory=list)

    @property
    def passed_count(self) -> int:
        return sum(1 for r in self.rules if r.status == "PASS")

    def to_output(self) -> dict[str, Any]:
        return {
            "policy_ok": self.policy_ok,
            "rules": [r.to_dict() for r in self.rules],
            "violations": self.violations,
            "rules_fired": [r.rule_id or r.rule_name for r in self.rules],
            "passed_count": self.passed_count,
            "total_rules": len(self.rules),
            "summary": f"{self.passed_count}/{len(self.rules)} rules passed",
            "symbolic_proof_id": f"SP-{int(time.time()) % 100000:05d}",
            "jurisdiction": "Enterprise Policy Framework v4.1",
            "department": self.department,
            "amount": self.amount,
            "vendor": self.vendor,
            "remaining_budget": self.remaining_budget,
            "cfo_threshold": CFO_APPROVAL_THRESHOLD,
            "vendor_classification": self.vendor_classification,
            "vendor_risk_level": self.vendor_risk_level,
            "vendor_reasoning": self.vendor_reasoning,
            "governance_severity": self.governance_severity,
            "governance_risk": self.governance_risk,
            "governance_score": self.governance_score,
            "governance_recommendation": self.governance_recommendation,
            "policy_violation_summary": self.policy_violation_summary,
        }


def _remaining_budget(department: str) -> int:
    ledger = DEPARTMENT_BUDGETS.get(department, DEFAULT_BUDGET)
    return max(0, ledger["allocated"] - ledger["spent"])


def _severity(rule_id: str) -> RuleSeverity:
    return RULE_SEVERITY.get(rule_id, "hard")


def _validate_cfo_threshold(amount: int) -> RuleResult:
    rid = "RULE_CFO_APPROVAL"
    if amount > CFO_APPROVAL_THRESHOLD:
        return RuleResult(
            rule_id=rid,
            rule_name="CFO Approval Threshold",
            severity=_severity(rid),
            risk_level="MEDIUM",
            governance_status="ESCALATE",
            status="FAIL",
            reason=(
                f"Amount ₹{amount:,} exceeds ₹{CFO_APPROVAL_THRESHOLD:,} — "
                "CFO approval required before disbursement."
            ),
        )
    return RuleResult(
        rule_id=rid,
        rule_name="CFO Approval Threshold",
        severity=_severity(rid),
        risk_level="LOW",
        governance_status="PASS",
        status="PASS",
        reason=(
            f"Amount ₹{amount:,} is within autonomous approval limit "
            f"(≤ ₹{CFO_APPROVAL_THRESHOLD:,})."
        ),
    )


def _validate_budget(amount: int, department: str, remaining: int) -> RuleResult:
    rid = "RULE_BUDGET"
    if amount <= 0:
        return RuleResult(
            rule_id=rid,
            rule_name="Department Budget Compliance",
            severity="soft",
            risk_level="MEDIUM",
            governance_status="ESCALATE",
            status="FAIL",
            reason=(
                "Unable to validate budget because request amount is missing/zero. "
                "Structured correction required before autonomous approval."
            ),
        )
    if amount > remaining:
        return RuleResult(
            rule_id=rid,
            rule_name="Department Budget Compliance",
            severity=_severity(rid),
            risk_level="HIGH",
            governance_status="REJECT",
            status="FAIL",
            reason=(
                f"Budget violation: requested ₹{amount:,} exceeds "
                f"{department} remaining budget of ₹{remaining:,}."
            ),
        )
    utilization = ((DEPARTMENT_BUDGETS.get(department, DEFAULT_BUDGET)["spent"] + amount)
                   / DEPARTMENT_BUDGETS.get(department, DEFAULT_BUDGET)["allocated"] * 100)
    return RuleResult(
        rule_id=rid,
        rule_name="Department Budget Compliance",
        severity=_severity(rid),
        risk_level="LOW",
        governance_status="PASS",
        status="PASS",
        reason=(
            f"Within {department} budget — ₹{remaining:,} remaining "
            f"(post-request utilization ≈ {utilization:.0f}%)."
        ),
    )


def _vendor_is_well_formed(vendor: str) -> bool:
    if not vendor or vendor == "Unknown":
        return False
    if len(vendor) < 3:
        return False
    # At least one alphabetic token
    return bool(re.search(r"[A-Za-z]{2,}", vendor))


def _classify_vendor(vendor: str) -> tuple[VendorClass, VendorRisk, RuleSeverity, str]:
    if not _vendor_is_well_formed(vendor):
        return (
            "UNKNOWN",
            "MEDIUM",
            "soft",
            "Vendor not found in approved registry (unresolved or malformed vendor identity).",
        )

    for blocked in BLOCKED_VENDORS:
        if blocked.lower() in vendor.lower() or vendor.lower() in blocked.lower():
            return (
                "BLOCKED",
                "HIGH",
                "hard",
                "Vendor is on the enterprise fraud watchlist — payment must be rejected.",
            )

    if vendor in APPROVED_VENDORS:
        return (
            "APPROVED",
            "LOW",
            "soft",
            "Vendor verified in approved supplier registry.",
        )

    return (
        "UNKNOWN",
        "MEDIUM",
        "soft",
        "Vendor not found in approved registry — manual vendor onboarding review required.",
    )


def _validate_vendor(vendor: str) -> RuleResult:
    rid = "RULE_VENDOR"
    v_class, v_risk, v_severity, reason = _classify_vendor(vendor)
    if v_class == "APPROVED":
        return RuleResult(
            rule_id=rid,
            rule_name="Vendor Validation",
            severity=v_severity,
            risk_level=v_risk,
            governance_status="PASS",
            status="PASS",
            reason=f"Vendor '{vendor}' verified against approved supplier registry.",
        )

    if v_class == "BLOCKED":
        return RuleResult(
            rule_id=rid,
            rule_name="Vendor Validation",
            severity=v_severity,
            risk_level=v_risk,
            governance_status="REJECT",
            status="FAIL",
            reason=f"Vendor '{vendor}' is blocked. {reason}",
        )

    return RuleResult(
        rule_id=rid,
        rule_name="Vendor Validation",
        severity=v_severity,
        risk_level=v_risk,
        governance_status="ESCALATE",
        status="FAIL",
        reason=f"Vendor '{vendor}' not found in approved registry. {reason}",
    )


def _rule_to_governance_severity(rule: RuleResult) -> GovernanceSeverity:
    if rule.status == "PASS":
        return "INFO"
    if rule.severity == "hard" or rule.risk_level == "HIGH":
        return "CRITICAL"
    return "WARNING"


def _aggregate_governance(rules: list[RuleResult], vendor_rule: RuleResult) -> tuple[GovernanceSeverity, VendorRisk, int, str, list[str]]:
    score = 100
    summary: list[str] = []
    level_rank = {"INFO": 0, "WARNING": 1, "CRITICAL": 2}
    top_level: GovernanceSeverity = "INFO"
    risk: VendorRisk = "LOW"

    for r in rules:
        sev = _rule_to_governance_severity(r)
        if level_rank[sev] > level_rank[top_level]:
            top_level = sev

        if r.status == "FAIL":
            summary.append(f"{r.rule_name}: {r.reason}")
            if r.severity == "hard":
                score -= 40
            elif r.risk_level == "MEDIUM":
                score -= 18
            else:
                score -= 12

    if top_level == "CRITICAL":
        risk = "HIGH"
    elif vendor_rule.risk_level == "HIGH":
        risk = "HIGH"
    elif top_level == "WARNING" or vendor_rule.risk_level == "MEDIUM":
        risk = "MEDIUM"
    else:
        risk = "LOW"

    if top_level == "CRITICAL":
        rec = "Reject"
    elif top_level == "WARNING":
        rec = "Escalate"
    else:
        rec = "Approve"

    score = max(0, min(100, score))
    return top_level, risk, score, rec, summary


def validate(
    amount: int,
    department: str = "Unknown",
    vendor: str = "Unknown",
) -> GovernanceVerdict:
    """Run all governance rules against extracted request fields."""
    remaining = _remaining_budget(department)

    vendor_rule = _validate_vendor(vendor)
    rules = [
        _validate_cfo_threshold(amount),
        _validate_budget(amount, department, remaining),
        vendor_rule,
    ]

    violations = [r.reason for r in rules if r.status == "FAIL"]
    gov_sev, gov_risk, gov_score, gov_rec, summary = _aggregate_governance(rules, vendor_rule)
    policy_ok = len(violations) == 0

    return GovernanceVerdict(
        policy_ok=policy_ok,
        rules=rules,
        violations=violations,
        department=department,
        amount=amount,
        vendor=vendor,
        remaining_budget=remaining,
        vendor_classification=vendor_rule.governance_status,
        vendor_risk_level=vendor_rule.risk_level,
        vendor_reasoning=vendor_rule.reason,
        governance_severity=gov_sev,
        governance_risk=gov_risk,
        governance_score=gov_score,
        governance_recommendation=gov_rec,
        policy_violation_summary=summary,
    )


class GovernorAgent:
    """Symbolic governor for enterprise finance and procurement governance."""

    def __init__(self) -> None:
        self._interaction = InteractionEngine()

    def evaluate(
        self,
        extraction: dict[str, Any],
        *,
        raw_text: str = "",
        evidence: list[dict[str, Any]] | None = None,
    ) -> dict[str, Any]:
        domain = extraction.get("domain", "enterprise_finance")
        if domain == "procurement" or is_procurement_request(raw_text):
            return self._evaluate_procurement(extraction, evidence)
        amount = int(extraction.get("amount") or 0)
        department = extraction.get("department") or "Unknown"
        vendor = extraction.get("vendor") or "Unknown"
        verdict = validate(amount, department, vendor)
        return verdict.to_output()

    def _evaluate_procurement(
        self,
        extraction: dict[str, Any],
        evidence: list[dict[str, Any]] | None,
    ) -> dict[str, Any]:
        facts = dict(extraction.get("facts", {}) or {})
        for key in (
            "amount",
            "vendor",
            "department",
            "entity",
            "procurement_route",
            "gem_availability",
            "gem_exception_valid",
            "tender_mode",
            "related_procurement_present",
            "splitting_intent_indicator",
            "purchase_committee_formed",
            "purchase_committee_approval",
            "single_source_justification",
            "proprietary_status",
        ):
            if key not in facts and extraction.get(key) is not None:
                facts[key] = extraction.get(key)
        if not facts:
            facts = {
                "amount": extraction.get("amount"),
                "vendor": extraction.get("vendor"),
                "entity": extraction.get("department"),
            }
        eval_out = self._interaction.evaluate(facts, evidence, domain="procurement")
        policy_results = eval_out["policy_results"]
        passed = sum(1 for r in policy_results if r["status"] == "PASS")
        failed = [r for r in policy_results if r["status"] == "FAIL"]
        unknown = [r for r in policy_results if r["status"] == "UNKNOWN"]
        review = [r for r in policy_results if r["status"] == "REVIEW_REQUIRED"]

        rules = []
        for r in policy_results:
            st = r["status"]
            rule_st = "PASS" if st == "PASS" else "FAIL" if st == "FAIL" else "FAIL"
            if st in ("UNKNOWN", "REVIEW_REQUIRED", "NOT_APPLICABLE"):
                rule_st = "FAIL" if st in ("UNKNOWN", "REVIEW_REQUIRED") else "PASS"
            rules.append({
                "rule_id": r["policy_id"],
                "rule_name": r["policy_id"],
                "status": rule_st,
                "reason": r.get("explanation", ""),
                "severity": "hard" if st == "FAIL" else "soft",
                "risk_level": "HIGH" if st == "FAIL" else "MEDIUM" if st == "REVIEW_REQUIRED" else "LOW",
                "governance_status": st,
                "policy_status": st,
                "source_reference": r.get("source_reference"),
                "evidence_status": r.get("evidence_status"),
            })

        policy_ok = len(failed) == 0 and len(unknown) == 0 and len(review) == 0
        violations = [r.get("explanation", "") for r in failed + review + unknown]

        amount = int(unwrap(facts.get("amount")) or extraction.get("amount") or 0)
        vendor = unwrap(facts.get("vendor")) or extraction.get("vendor", "Unknown")
        department = unwrap(facts.get("entity")) or extraction.get("department", "Unknown")

        gov_sev = "CRITICAL" if failed else "WARNING" if review or unknown else "INFO"
        gov_risk = "HIGH" if failed else "MEDIUM" if review else "LOW"
        gov_score = max(0, 100 - 25 * len(failed) - 10 * len(review) - 8 * len(unknown))
        gov_rec = "Reject" if failed else "Escalate" if review or unknown else "Approve"

        return {
            "policy_ok": policy_ok,
            "rules": rules,
            "violations": violations,
            "rules_fired": [r["policy_id"] for r in policy_results],
            "passed_count": passed,
            "total_rules": len(policy_results),
            "summary": f"{passed}/{len(policy_results)} policies passed",
            "symbolic_proof_id": f"SP-{int(time.time()) % 100000:05d}",
            "jurisdiction": "GFR 2017 / Procurement Manual 2024",
            "department": department,
            "amount": amount,
            "vendor": vendor,
            "domain": "procurement",
            "policy_results": policy_results,
            "applicable_policies": eval_out.get("applicable_policies", []),
            "procurement_route": eval_out.get("procurement_route"),
            "interaction_notes": eval_out.get("interaction_notes", []),
            "governance_severity": gov_sev,
            "governance_risk": gov_risk,
            "governance_score": gov_score,
            "governance_recommendation": gov_rec,
            "policy_violation_summary": violations[:5],
            "vendor_classification": "PROCUREMENT",
            "vendor_risk_level": gov_risk,
            "vendor_reasoning": violations[0] if violations else "Procurement policy evaluation complete.",
            "remaining_budget": 0,
            "cfo_threshold": CFO_APPROVAL_THRESHOLD,
        }


def render_rule_cards_html(governor_output: dict[str, Any]) -> str:
    """Render PASS/FAIL rule validation cards for Streamlit."""
    rules = governor_output.get("rules", [])
    if not rules:
        return '<p style="color:#64748b;font-size:0.85rem;">No rule evaluations yet.</p>'

    passed = governor_output.get("passed_count", 0)
    total = governor_output.get("total_rules", len(rules))
    policy_ok = governor_output.get("policy_ok", False)
    banner_class = "pass" if policy_ok else "fail"
    banner_text = "ALL RULES PASSED" if policy_ok else "POLICY VIOLATIONS DETECTED"
    vendor_class = governor_output.get("vendor_classification", "UNKNOWN")
    vendor_risk = governor_output.get("vendor_risk_level", "MEDIUM")
    vendor_reason = governor_output.get("vendor_reasoning", "Vendor reasoning unavailable.")

    cards_html = ""
    for rule in rules:
        status = rule.get("status", "FAIL")
        css = status.lower()
        icon = "✓" if status == "PASS" else "✕"
        sev = rule.get("severity", "hard").upper()
        sev_css = rule.get("severity", "hard")
        risk = rule.get("risk_level", "LOW").upper()
        risk_css = rule.get("risk_level", "LOW").lower()
        cards_html += f"""
        <div class="rule-card {css}">
            <div class="rule-card-top">
                <span class="rule-name">{rule.get('rule_name', 'Rule')}
                    <span class="rule-severity {sev_css}">{sev}</span>
                    <span class="vendor-risk-chip {risk_css}">{risk}</span>
                </span>
                <span class="rule-status {css}"><span class="rule-icon">{icon}</span>{status}</span>
            </div>
            <p class="rule-reason">{rule.get('reason', '')}</p>
        </div>
        """

    return f"""
    <div class="governor-rules-panel">
        <div class="governor-rules-header">
            <span class="governor-rules-title">Rule validation</span>
            <span class="governor-policy-banner {banner_class}">{banner_text}</span>
        </div>
        <div class="vendor-governance-strip">
            <span class="vendor-governance-status {vendor_class.lower()}">{vendor_class}</span>
            <span class="vendor-risk-chip {vendor_risk.lower()}">{vendor_risk} RISK</span>
            <span class="vendor-governance-reason">{vendor_reason}</span>
        </div>
        <div class="governor-rules-score">{passed}/{total} passed</div>
        <div class="rule-cards-stack">{cards_html}</div>
    </div>
    """


def render_governance_dashboard_html(governor_output: dict[str, Any]) -> str:
    severity = governor_output.get("governance_severity", "INFO")
    risk = governor_output.get("governance_risk", "LOW")
    score = governor_output.get("governance_score", 0)
    rec = governor_output.get("governance_recommendation", "Escalate")
    violations = governor_output.get("policy_violation_summary", [])
    v_html = (
        "".join(f'<li style="margin:0.2rem 0;">{v}</li>' for v in violations[:4])
        if violations
        else "<li>No active policy violations.</li>"
    )
    sev_color = {"INFO": "#38bdf8", "WARNING": "#fbbf24", "CRITICAL": "#fb7185"}.get(severity, "#94a3b8")
    risk_color = {"LOW": "#34d399", "MEDIUM": "#fbbf24", "HIGH": "#fb7185"}.get(risk, "#94a3b8")
    return f"""
    <div class="governor-rules-panel" style="margin-top:0.8rem;">
      <div class="governor-rules-header">
        <span class="governor-rules-title">Governance Intelligence</span>
        <span class="governor-policy-banner" style="border-color:{sev_color};color:{sev_color};">{severity}</span>
      </div>
      <div class="audit-trail-summary">
        <div class="audit-summary-chip"><span class="chip-label">Governance Score</span><span class="chip-value">{score}/100</span></div>
        <div class="audit-summary-chip"><span class="chip-label">Risk Classification</span><span class="chip-value" style="color:{risk_color};">{risk}</span></div>
        <div class="audit-summary-chip"><span class="chip-label">Recommendation Engine</span><span class="chip-value">{rec}</span></div>
      </div>
      <div class="vendor-governance-strip" style="margin-top:0.7rem;">
        <span class="vendor-governance-status">Policy Violation Summary</span>
        <div class="vendor-governance-reason" style="width:100%;"><ul style="padding-left:1rem;margin:0.35rem 0 0;">{v_html}</ul></div>
      </div>
    </div>
    """
