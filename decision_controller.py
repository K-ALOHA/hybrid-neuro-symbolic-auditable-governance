"""
Decision Controller — deterministic synthesis of governance outcomes.

Policy-level: PASS, FAIL, NOT_APPLICABLE, UNKNOWN, REVIEW_REQUIRED
Final: PROCEED, REJECT, ESCALATE, INSUFFICIENT_EVIDENCE, CONDITIONALLY_ALLOWED

Legacy mapping: APPROVE → PROCEED for enterprise finance demo compatibility.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Literal

PolicyStatus = Literal["PASS", "FAIL", "NOT_APPLICABLE", "UNKNOWN", "REVIEW_REQUIRED"]
DecisionOutcome = Literal[
    "PROCEED", "REJECT", "ESCALATE", "INSUFFICIENT_EVIDENCE", "CONDITIONALLY_ALLOWED",
    "APPROVE",  # legacy alias
]
RiskLevel = Literal["LOW", "MEDIUM", "HIGH", "CRITICAL"]

# Legacy enterprise outcomes
LegacyOutcome = Literal["APPROVE", "ESCALATE", "REJECT"]


@dataclass
class DecisionResult:
    decision: DecisionOutcome
    risk_level: RiskLevel
    explanation: str
    hard_failures: list[str] = field(default_factory=list)
    soft_failures: list[str] = field(default_factory=list)
    policy_failures: list[str] = field(default_factory=list)
    unknown_policies: list[str] = field(default_factory=list)
    review_policies: list[str] = field(default_factory=list)
    procurement_route: str = "unknown"
    trace_id: str = ""
    amount: int = 0
    department: str = "Unknown"
    vendor: str = "Unknown"
    legacy_decision: str = ""
    decision_context: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        css = self.decision.lower().replace("_", "-")
        legacy = self.legacy_decision or _to_legacy(self.decision)
        payload = {
            "decision": self.decision,
            "verdict": self.decision,
            "label": css,
            "legacy_decision": legacy,
            "risk_level": self.risk_level,
            "explanation": self.explanation,
            "summary": self.explanation,
            "hard_failures": self.hard_failures,
            "soft_failures": self.soft_failures,
            "policy_failures": self.policy_failures,
            "unknown_policies": self.unknown_policies,
            "review_policies": self.review_policies,
            "procurement_route": self.procurement_route,
            "trace_id": self.trace_id,
            "amount": self.amount,
            "amount_usd": float(self.amount),
            "department": self.department,
            "vendor": self.vendor,
            "decision_context": self.decision_context,
        }
        return payload


def _to_legacy(decision: DecisionOutcome) -> str:
    mapping = {
        "PROCEED": "APPROVE",
        "CONDITIONALLY_ALLOWED": "APPROVE",
        "REJECT": "REJECT",
        "ESCALATE": "ESCALATE",
        "INSUFFICIENT_EVIDENCE": "ESCALATE",
        "APPROVE": "APPROVE",
    }
    return mapping.get(decision, "ESCALATE")


def _failed_rules_by_severity(governor: dict[str, Any]) -> tuple[list[dict], list[dict]]:
    hard, soft = [], []
    for rule in governor.get("rules", []):
        if rule.get("status") != "FAIL":
            continue
        (soft if rule.get("severity", "hard") == "soft" else hard).append(rule)
    return hard, soft


def _analyze_policy_results(policy_results: list[dict[str, Any]]) -> dict[str, list[str]]:
    out = {"fail": [], "unknown": [], "review": [], "pass": []}
    for r in policy_results:
        st = r.get("status", "UNKNOWN")
        pid = r.get("policy_id", "?")
        if st == "FAIL":
            out["fail"].append(pid)
        elif st == "UNKNOWN":
            out["unknown"].append(pid)
        elif st == "REVIEW_REQUIRED":
            out["review"].append(pid)
        elif st == "PASS":
            out["pass"].append(pid)
    return out


def _has_conflicting_evidence(policy_results: list[dict[str, Any]]) -> bool:
    for r in policy_results:
        ev = r.get("evidence_status", {})
        if any(v == "CONFLICTING" for v in ev.values()):
            return True
    return False


def _is_exception_route(neural: dict[str, Any], route: str, policy_results: list[dict[str, Any]] | None = None) -> bool:
    """Return True when the procurement is being executed through an exception route.

    This matters because a compliant policy outcome on an exception route is not the same
    as unconditional approval: the authority has already validated the exception, but the
    case still has a formal approval/exception posture that warrants conditional allowance.
    """
    extraction = neural.get("extraction", neural) or {}
    route_name = str(route or "").strip().lower()

    if route_name == "single_tender":
        if bool(
            extraction.get("proprietary_status")
            or extraction.get("single_source_justification")
            or extraction.get("single_tender")
        ):
            return True
    elif route_name == "direct_purchase":
        if bool(
            extraction.get("gem_exception_valid")
            or extraction.get("outside_gem_evidence")
            or extraction.get("gem_availability") is True
        ):
            return True

    if policy_results:
        route_policies = {r.get("policy_id") for r in policy_results if r.get("policy_id")}
        if "P008" in route_policies and route_name == "single_tender":
            return True
        if "P002" in route_policies and route_name == "direct_purchase":
            return True

    return False


def _policy_statuses(policy_results: list[dict[str, Any]] | None) -> dict[str, str]:
    return {
        str(r.get("policy_id")): str(r.get("status", "UNKNOWN"))
        for r in (policy_results or [])
        if r.get("policy_id")
    }


def _policy_semantic_polarity(policy_results: list[dict[str, Any]] | None) -> dict[str, str]:
    polarity: dict[str, str] = {}
    for r in policy_results or []:
        pid = r.get("policy_id")
        if not pid:
            continue
        status = str(r.get("status", "UNKNOWN"))
        if status == "FAIL":
            polarity[str(pid)] = "violation"
        else:
            polarity[str(pid)] = "compliance"
    return polarity


def _is_legal_procurement_route(route: str | None) -> bool:
    normalized = str(route or "").strip().lower()
    if not normalized or normalized in {"unknown", "none", "null", "n/a"}:
        return False
    return normalized in {
        "gem",
        "direct_purchase",
        "limited_tender",
        "single_tender",
        "purchase_committee",
        "open_tender",
        "standard_bidding",
    }


def _build_decision_context(neural: dict[str, Any], route: str, policy_results: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    extraction = neural.get("extraction", neural) or {}
    route_name = str(route or "").strip().lower()
    explicit_route = str(extraction.get("procurement_route") or extraction.get("route") or route_name or "unknown").lower()
    policy_ids = [r.get("policy_id") for r in (policy_results or []) if r.get("policy_id")]
    policy_statuses = _policy_statuses(policy_results)
    exception_route = _is_exception_route(neural, route_name, policy_results)
    route_is_legal = bool(
        _is_legal_procurement_route(explicit_route)
        or _is_legal_procurement_route(route_name)
        or explicit_route not in {"", "unknown", "none", "null", "n/a"}
    )
    exception_type = "single_tender" if route_name == "single_tender" else "direct_purchase" if route_name == "direct_purchase" else "route_exception" if exception_route else None
    authority_required = bool(
        route_name in {"single_tender", "direct_purchase", "purchase_committee"}
        or exception_route
    )
    authority_role = "PAC" if route_name == "single_tender" else "Procurement Committee" if route_name == "purchase_committee" else "Competent Authority" if route_name == "direct_purchase" else "Approving Authority"
    evidence_status = {
        str(r.get("policy_id")): r.get("evidence_status", {}) for r in (policy_results or []) if r.get("policy_id")
    }
    unresolved_conditions = []
    conflict_flags = []
    for r in policy_results or []:
        pid = r.get("policy_id")
        status = r.get("status")
        if status in {"UNKNOWN", "REVIEW_REQUIRED"}:
            unresolved_conditions.append(str(pid))
        ev = r.get("evidence_status") or {}
        if isinstance(ev, dict) and any(v == "CONFLICTING" for v in ev.values()):
            conflict_flags.append(str(pid))
    conditional_approval_required = bool(
        exception_route
        and not any(r.get("status") in {"FAIL", "UNKNOWN"} for r in (policy_results or []))
    )
    has_explicit_authority = bool(
        extraction.get("purchase_committee_approval")
        or extraction.get("committee_approval_verified")
        or extraction.get("authority_verified")
        or extraction.get("pac_approval")
    )
    review_status_present = any(
        str(status) == "REVIEW_REQUIRED"
        for status in policy_statuses.values()
    )
    authority_verified = bool(
        not conflict_flags
        and (
            not authority_required
            or (route_name == "single_tender" and (
                bool(extraction.get("single_source_justification") or extraction.get("proprietary_status"))
                or review_status_present
            ))
            or (route_name == "direct_purchase" and bool(extraction.get("gem_exception_valid") or extraction.get("outside_gem_evidence")))
            or (route_name == "purchase_committee" and has_explicit_authority)
            or (route_name not in {"single_tender", "direct_purchase", "purchase_committee"} and not authority_required)
        )
    )
    evidence_sufficient = bool(
        not unresolved_conditions
        and not conflict_flags
        and all(
            str(status) not in {"UNKNOWN", "REVIEW_REQUIRED"}
            for status in policy_statuses.values()
        )
    )
    return {
        "procurement_route": route_name,
        "route": route_name,
        "route_reason": explicit_route,
        "route_constraint_status": "EXCEPTION_ROUTE" if exception_route else "COMPLIANT",
        "route_is_legal": route_is_legal,
        "route_is_explicit": bool(extraction.get("procurement_route") or extraction.get("route")),
        "explicit_route": explicit_route,
        "applicable_policies": policy_ids,
        "policy_statuses": policy_statuses,
        "policy_semantic_polarity": _policy_semantic_polarity(policy_results),
        "exception_route": exception_route,
        "is_exception_route": exception_route,
        "exception_type": exception_type,
        "requires_authority_validation": authority_required,
        "authority_required": authority_required,
        "authority_role": authority_role,
        "authority_verified": authority_verified,
        "evidence_status": evidence_status,
        "unresolved_conditions": unresolved_conditions,
        "conflict_flags": conflict_flags,
        "conditional_approval_required": conditional_approval_required,
        "evidence_sufficient": evidence_sufficient,
        "policy_ids": policy_ids,
    }


def decide_procurement(
    *,
    neural: dict[str, Any],
    policy_evaluation: dict[str, Any],
    parsed: dict[str, Any],
    decision_context: dict[str, Any] | None = None,
) -> DecisionResult:
    extraction = neural.get("extraction", neural)
    amount = int(extraction.get("amount") or parsed.get("amount_usd") or 0)
    department = extraction.get("department") or parsed.get("department", "Unknown")
    vendor = extraction.get("vendor") or parsed.get("vendor", "Unknown")
    policy_results = policy_evaluation.get("policy_results", [])
    route = policy_evaluation.get("procurement_route", "unknown")
    decision_context = _build_decision_context(neural, route, policy_results) if decision_context is None else {
        **_build_decision_context(neural, route, policy_results),
        **decision_context,
    }

    analysis = _analyze_policy_results(policy_results)
    conflicting = _has_conflicting_evidence(policy_results)

    verified_failures = [p for p in analysis["fail"]]
    critical_unknown = analysis["unknown"]
    review = analysis["review"]
    exception_route = bool(decision_context.get("exception_route") or decision_context.get("is_exception_route") or _is_exception_route(neural, route, policy_results))
    route_is_legal = bool(decision_context.get("route_is_legal", _is_legal_procurement_route(route)))
    authority_required = bool(decision_context.get("authority_required") or decision_context.get("requires_authority_validation") or route in {"single_tender", "direct_purchase", "purchase_committee"} or exception_route)
    authority_verified = bool(decision_context.get("authority_verified", True))
    conditional_approval_required = bool(
        decision_context.get("conditional_approval_required")
        or (exception_route and not verified_failures and not critical_unknown and not conflicting)
    )
    policy_all_pass = bool(policy_results) and not verified_failures and not critical_unknown and not review and not conflicting
    evidence_sufficient = bool(decision_context.get("evidence_sufficient", not critical_unknown and not conflicting and not review))

    if verified_failures:
        outcome: DecisionOutcome = "REJECT"
        explanation = (
            f"Mandatory verified policy violation(s): {', '.join(verified_failures)}. "
            + "; ".join(
                r.get("explanation", "") for r in policy_results if r.get("policy_id") in verified_failures
            )[:500]
        )
    elif conflicting:
        outcome = "ESCALATE"
        explanation = "Conflicting policy-critical evidence detected — human review required."
    elif critical_unknown:
        outcome = "INSUFFICIENT_EVIDENCE"
        explanation = (
            f"Missing policy-critical information for: {', '.join(critical_unknown)}. "
            "Cannot determine compliance without additional facts/evidence."
        )
    elif not route_is_legal:
        outcome = "ESCALATE"
        explanation = f"Requested procurement route '{route}' is not a legal route for the current governance context."
    elif authority_required and not authority_verified:
        outcome = "ESCALATE"
        explanation = (
            f"Authority validation is required for route '{route}' before approval. "
            "Explicit authority verification is missing."
        )
    elif review:
        allow_review_exception = bool(
            exception_route and (authority_verified is not False or not authority_required)
        )
        outcome = "CONDITIONALLY_ALLOWED" if allow_review_exception or conditional_approval_required else "ESCALATE"
        explanation = (
            f"Exception or unverified evidence for: {', '.join(review)}. "
            + ("Conditional approval pending authority verification." if allow_review_exception or conditional_approval_required else "Human review required before approval.")
        )
    elif exception_route and authority_required and authority_verified:
        outcome = "CONDITIONALLY_ALLOWED"
        explanation = (
            f"Exception procurement route '{route}' satisfies the policy conditions, "
            "but remains subject to formal authority validation and post-award compliance checks."
        )
    elif policy_all_pass and route_is_legal and not exception_route:
        outcome = "PROCEED"
        explanation = (
            f"All evaluated procurement policies satisfied. Recommended route: {route}."
        )
    elif exception_route or conditional_approval_required:
        outcome = "CONDITIONALLY_ALLOWED"
        explanation = (
            f"Exception procurement route '{route}' satisfies the policy conditions, "
            "but remains subject to formal authority validation and post-award compliance checks."
        )
    elif policy_all_pass:
        outcome = "PROCEED"
        explanation = (
            f"All evaluated procurement policies satisfied. Recommended route: {route}."
        )
    else:
        outcome = "ESCALATE" if not evidence_sufficient else "PROCEED"
        explanation = (
            f"Governance evaluation requires additional evidence before final approval for route '{route}'."
            if not evidence_sufficient else f"All evaluated procurement policies satisfied. Recommended route: {route}."
        )

    risk: RiskLevel = "LOW"
    if outcome == "REJECT":
        risk = "CRITICAL" if len(verified_failures) > 1 else "HIGH"
    elif outcome in ("ESCALATE", "INSUFFICIENT_EVIDENCE"):
        risk = "HIGH" if conflicting else "MEDIUM"
    elif outcome == "CONDITIONALLY_ALLOWED":
        risk = "MEDIUM"

    return DecisionResult(
        decision=outcome,
        risk_level=risk,
        explanation=explanation,
        policy_failures=verified_failures,
        unknown_policies=critical_unknown,
        review_policies=review,
        procurement_route=route,
        trace_id=f"DEC-{datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S')}",
        amount=amount,
        department=department,
        vendor=vendor,
        legacy_decision=_to_legacy(outcome),
        decision_context={
            "procurement_route": route,
            "route_is_legal": route_is_legal,
            "is_exception_route": exception_route,
            "authority_required": authority_required,
            "authority_verified": authority_verified,
            "conditional_approval_required": conditional_approval_required,
            "policy_statuses": dict(_policy_statuses(policy_results)),
            "evidence_sufficient": evidence_sufficient,
        },
    )


def decide_enterprise(
    *,
    neural: dict[str, Any],
    governor: dict[str, Any],
    auditor: dict[str, Any],
    parsed: dict[str, Any],
) -> DecisionResult:
    """Legacy enterprise finance decision logic."""
    extraction = neural.get("extraction", neural)
    amount = int(extraction.get("amount") or parsed.get("amount_usd") or 0)
    department = extraction.get("department") or parsed.get("department", "Unknown")
    vendor = extraction.get("vendor") or parsed.get("vendor", "Unknown")

    hard_failed, soft_failed = _failed_rules_by_severity(governor)
    hard_names = [r["rule_name"] for r in hard_failed]
    soft_names = [r["rule_name"] for r in soft_failed]
    input_quality = neural.get("input_quality", "VALID")

    if hard_failed:
        outcome: DecisionOutcome = "REJECT"
    elif input_quality == "MALFORMED":
        outcome = "ESCALATE"
    elif amount <= 0:
        outcome = "ESCALATE"
    elif soft_failed or neural.get("confidence", 1.0) < 0.65:
        outcome = "ESCALATE"
    else:
        outcome = "PROCEED"

    risk = _compute_risk(outcome, amount, neural, parsed, len(hard_failed), len(soft_failed))
    explanation = _build_enterprise_explanation(outcome, hard_failed, soft_failed, neural, auditor or {})

    return DecisionResult(
        decision=outcome,
        risk_level=risk,
        explanation=explanation,
        hard_failures=hard_names,
        soft_failures=soft_names,
        trace_id=f"DEC-{datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S')}",
        amount=amount,
        department=department,
        vendor=vendor,
        legacy_decision=_to_legacy(outcome),
    )


def _compute_risk(outcome, amount, neural, parsed, hard_count, soft_count) -> RiskLevel:
    if outcome == "REJECT" or hard_count > 0:
        return "CRITICAL" if hard_count > 1 or amount > 1_000_000 else "HIGH"
    flags = parsed.get("risk_flags", [])
    if outcome == "ESCALATE" or soft_count > 0:
        return "HIGH" if "compliance_sensitive" in flags or amount > 500_000 else "MEDIUM"
    if neural.get("confidence", 1.0) < 0.85 or "expedited_request" in flags:
        return "MEDIUM"
    return "LOW"


def _build_enterprise_explanation(outcome, hard, soft, neural, auditor) -> str:
    if outcome == "REJECT":
        return (
            "Request rejected because mandatory hard governance rules failed: "
            + "; ".join(r["reason"] for r in hard) + "."
        )
    if outcome == "ESCALATE":
        parts = [r["reason"] for r in soft]
        return "Request escalated for human review — " + " ".join(parts)
    return "Request approved for staged disbursement. All governance rules passed."


def decide(
    *,
    neural: dict[str, Any],
    governor: dict[str, Any],
    auditor: dict[str, Any],
    parsed: dict[str, Any],
    policy_evaluation: dict[str, Any] | None = None,
    decision_context: dict[str, Any] | None = None,
) -> DecisionResult:
    domain = neural.get("domain", parsed.get("domain", "enterprise_finance"))
    if domain == "procurement" and policy_evaluation:
        return decide_procurement(
            neural=neural,
            policy_evaluation=policy_evaluation,
            parsed=parsed,
            decision_context=decision_context,
        )
    return decide_enterprise(neural=neural, governor=governor, auditor=auditor, parsed=parsed)


class DecisionController:
    def evaluate(
        self,
        neural: dict[str, Any],
        governor: dict[str, Any],
        auditor: dict[str, Any],
        parsed: dict[str, Any],
        policy_evaluation: dict[str, Any] | None = None,
        decision_context: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        return decide(
            neural=neural,
            governor=governor,
            auditor=auditor,
            parsed=parsed,
            policy_evaluation=policy_evaluation,
            decision_context=decision_context,
        ).to_dict()


def render_decision_html(decision: dict[str, Any]) -> str:
    outcome = decision.get("decision", "ESCALATE")
    display = outcome.replace("_", " ")
    css = outcome.lower().replace("_", "-")
    if css in ("proceed", "conditionally-allowed", "approve"):
        css = "approve"
    elif css == "reject":
        css = "reject"
    else:
        css = "escalate"
    risk = decision.get("risk_level", "MEDIUM")
    risk_css = risk.lower()
    explanation = decision.get("explanation", "")
    trace = decision.get("trace_id", "—")
    amount = decision.get("amount", 0)
    dept = decision.get("department", "—")
    vendor = decision.get("vendor", "—")
    route = decision.get("procurement_route", "")

    icons = {
        "PROCEED": "✓", "APPROVE": "✓", "CONDITIONALLY_ALLOWED": "◐",
        "ESCALATE": "⚠", "INSUFFICIENT_EVIDENCE": "?",
        "REJECT": "✕",
    }
    icon = icons.get(outcome, "◈")

    triggers = ""
    for label, key, cls in (
        ("Hard", "hard_failures", "hard"),
        ("Soft", "soft_failures", "soft"),
        ("Policy", "policy_failures", "hard"),
        ("Unknown", "unknown_policies", "soft"),
    ):
        items = decision.get(key, [])
        if items:
            triggers += f'<span class="decision-trigger {cls}">{label}: {", ".join(items)}</span>'

    route_html = f'<div class="decision-meta-item"><span>Route</span><strong>{route}</strong></div>' if route else ""

    return f"""
    <div class="decision-hero {css}">
        <div class="decision-hero-glow"></div>
        <div class="decision-hero-inner">
            <div class="decision-hero-top">
                <span class="decision-hero-label">Final Decision</span>
                <span class="decision-risk risk-{risk_css}">{risk} RISK</span>
            </div>
            <div class="decision-hero-verdict">
                <span class="decision-hero-icon">{icon}</span>
                <span class="decision-hero-text">{display}</span>
            </div>
            <p class="decision-hero-explanation">{explanation}</p>
            <div class="decision-trigger-row">{triggers}</div>
            <div class="decision-hero-meta">
                <div class="decision-meta-item"><span>Trace</span><strong>{trace}</strong></div>
                <div class="decision-meta-item"><span>Amount</span><strong>₹{amount:,}</strong></div>
                <div class="decision-meta-item"><span>Department</span><strong>{dept}</strong></div>
                <div class="decision-meta-item"><span>Vendor</span><strong>{vendor}</strong></div>
                {route_html}
            </div>
        </div>
    </div>
    """
