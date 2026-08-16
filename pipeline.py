"""Unified neuro-symbolic governance pipeline."""

from __future__ import annotations

from typing import Any

from auditor_agent import AuditorAgent
from decision_controller import DecisionController
from governor_agent import GovernorAgent
from neural_agent import NeuralAgent
from policy.facts import is_procurement_request


class GovernancePipeline:
    def __init__(self) -> None:
        self.neural = NeuralAgent()
        self.governor = GovernorAgent()
        self.decision = DecisionController()
        self.auditor = AuditorAgent()

    def run(
        self,
        request_text: str,
        evidence: list[dict[str, Any]] | None = None,
        context: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        neural_out = self.neural.process(request_text)
        if context:
            extraction = neural_out.get("extraction", neural_out)
            extraction.update({
                k: v for k, v in context.items() if v is not None and k not in extraction
            })
            neural_out["extraction"] = extraction
        domain = neural_out.get("domain", "enterprise_finance")
        parsed = _parse_context(request_text, neural_out)

        gov_out = self.governor.evaluate(
            neural_out.get("extraction", neural_out),
            raw_text=request_text,
            evidence=evidence,
        )

        policy_eval = None
        if domain == "procurement" or gov_out.get("domain") == "procurement":
            policy_eval = {
                "policy_results": gov_out.get("policy_results", []),
                "applicable_policies": gov_out.get("applicable_policies", []),
                "procurement_route": gov_out.get("procurement_route"),
            }

        route_name = str(gov_out.get("procurement_route") or "unknown").strip().lower()
        exception_route = bool(
            route_name in {"single_tender", "direct_purchase"}
            or any(r.get("policy_id") in {"P008", "P002"} for r in gov_out.get("policy_results", []))
        )
        authority_required = bool(route_name in {"single_tender", "direct_purchase", "purchase_committee"} or exception_route)
        decision_context = {
            "procurement_route": route_name,
            "route": route_name,
            "route_reason": route_name or "route_inferred",
            "route_constraint_status": "EXCEPTION_ROUTE" if exception_route else "COMPLIANT",
            "route_is_legal": route_name in {"gem", "direct_purchase", "limited_tender", "single_tender", "purchase_committee", "open_tender", "standard_bidding"},
            "applicable_policies": [r.get("policy_id") for r in gov_out.get("policy_results", []) if r.get("policy_id")],
            "policy_statuses": {r.get("policy_id"): r.get("status") for r in gov_out.get("policy_results", []) if r.get("policy_id")},
            "policy_semantic_polarity": {r.get("policy_id"): "compliance" if r.get("status") == "PASS" else "violation" for r in gov_out.get("policy_results", []) if r.get("policy_id")},
            "exception_route": exception_route,
            "is_exception_route": exception_route,
            "exception_type": "single_tender" if route_name == "single_tender" else "direct_purchase" if route_name == "direct_purchase" else None,
            "authority_required": authority_required,
            "authority_role": "PAC" if route_name == "single_tender" else "Procurement Committee" if route_name == "purchase_committee" else "Competent Authority",
            "authority_verified": route_name not in {"purchase_committee"} or bool(gov_out.get("authority_verified")),
            "evidence_status": {r.get("policy_id"): r.get("evidence_status", {}) for r in gov_out.get("policy_results", []) if r.get("policy_id")},
            "unresolved_conditions": [],
            "conflict_flags": [],
            "conditional_approval_required": bool(route_name in {"single_tender", "direct_purchase"}),
            "evidence_sufficient": not any(r.get("status") in {"UNKNOWN", "REVIEW_REQUIRED"} for r in gov_out.get("policy_results", [])),
            "policy_ids": [r.get("policy_id") for r in gov_out.get("policy_results", []) if r.get("policy_id")],
        }

        decision_out = self.decision.evaluate(
            neural_out, gov_out, {}, parsed, policy_evaluation=policy_eval, decision_context=decision_context,
        )

        aud_out = self.auditor.record(
            request_text,
            neural=neural_out,
            governor=gov_out,
            decision=decision_out,
            parsed=parsed,
            policy_evaluation=policy_eval,
            evidence=evidence,
        )

        return {
            "neural": neural_out,
            "governor": gov_out,
            "decision": decision_out,
            "auditor": aud_out,
            "parsed": parsed,
            "policy_evaluation": policy_eval,
        }


def _parse_context(text: str, neural_out: dict[str, Any]) -> dict[str, Any]:
    text_l = text.lower()
    extraction = neural_out.get("extraction", neural_out)
    amount = float(extraction.get("amount") or 0)
    department = extraction.get("department", "Unknown")
    vendor = extraction.get("vendor", "Unknown")
    category = department.lower().replace(" ", "_") if department != "Unknown" else "general"
    if is_procurement_request(text):
        category = "procurement"

    risk_flags: list[str] = []
    if amount > 500_000:
        risk_flags.append("high_value_transaction")
    if any(w in text_l for w in ("urgent", "asap", "immediate", "override")):
        risk_flags.append("expedited_request")
    if vendor == "Unknown":
        risk_flags.append("vendor_unresolved")

    return {
        "raw": text,
        "amount_usd": amount,
        "department": department,
        "vendor": vendor,
        "category": category,
        "domain": neural_out.get("domain", "enterprise_finance"),
        "risk_flags": risk_flags,
        "extraction": extraction,
    }
