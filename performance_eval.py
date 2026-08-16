"""
Scenario-based performance evaluation for HNS-MAG.
"""

from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Any

from decision_controller import DecisionController
from demo_scenarios import DEMO_SCENARIOS, DemoScenario
from governor_agent import GovernorAgent
from neural_agent import NeuralAgent


@dataclass(frozen=True)
class ScenarioExpectation:
    amount: int
    department: str
    vendor: str
    rule_expectations: dict[str, str]  # rule_id -> PASS/FAIL


EXPECTATIONS: dict[str, ScenarioExpectation] = {
    "valid_approval": ScenarioExpectation(
        amount=300000,
        department="Operations",
        vendor="Vertex Logistics",
        rule_expectations={
            "RULE_CFO_APPROVAL": "PASS",
            "RULE_BUDGET": "PASS",
            "RULE_VENDOR": "PASS",
        },
    ),
    "budget_exceeded": ScenarioExpectation(
        amount=800000,
        department="Marketing",
        vendor="AdSpark Media",
        rule_expectations={
            "RULE_CFO_APPROVAL": "FAIL",
            "RULE_BUDGET": "FAIL",
            "RULE_VENDOR": "PASS",
        },
    ),
    "missing_cfo_approval": ScenarioExpectation(
        amount=600000,
        department="Marketing",
        vendor="AdSpark Media",
        rule_expectations={
            "RULE_CFO_APPROVAL": "FAIL",
            "RULE_BUDGET": "PASS",
            "RULE_VENDOR": "PASS",
        },
    ),
    "fraud_vendor": ScenarioExpectation(
        amount=250000,
        department="Unknown",
        vendor="Phantom Wire Transfers LLC",
        rule_expectations={
            "RULE_CFO_APPROVAL": "PASS",
            "RULE_BUDGET": "PASS",
            "RULE_VENDOR": "FAIL",
        },
    ),
    "legal_risk_contract": ScenarioExpectation(
        amount=550000,
        department="Finance",
        vendor="John Smith Consulting",
        rule_expectations={
            "RULE_CFO_APPROVAL": "FAIL",
            "RULE_BUDGET": "PASS",
            "RULE_VENDOR": "PASS",
        },
    ),
}


def _parse_context(text: str, neural_out: dict[str, Any]) -> dict[str, Any]:
    text_l = text.lower()
    ext = neural_out.get("extraction", neural_out)
    risk_flags: list[str] = []
    amount = float(ext.get("amount") or 0)
    if amount > 500_000:
        risk_flags.append("high_value_transaction")
    if any(w in text_l for w in ("urgent", "asap", "immediate", "override")):
        risk_flags.append("expedited_request")
    if any(w in text_l for w in ("offshore", "crypto", "anonymous")):
        risk_flags.append("compliance_sensitive")
    if ext.get("vendor") in ("Unknown", "", None):
        risk_flags.append("vendor_unresolved")
    return {
        "amount_usd": amount,
        "department": ext.get("department", "Unknown"),
        "vendor": ext.get("vendor", "Unknown"),
        "risk_flags": risk_flags,
        "extraction": ext,
    }


def _field_accuracy(extraction: dict[str, Any], exp: ScenarioExpectation) -> float:
    checks = [
        int((extraction.get("amount") or 0) == exp.amount),
        int((extraction.get("department") or "Unknown") == exp.department),
        int((extraction.get("vendor") or "Unknown") == exp.vendor),
    ]
    return sum(checks) / 3.0


def evaluate_performance() -> dict[str, Any]:
    neural = NeuralAgent()
    governor = GovernorAgent()
    decision = DecisionController()

    rows: list[dict[str, Any]] = []
    total_field_score = 0.0
    total_rule_checks = 0
    passed_rule_checks = 0
    consistent_decisions = 0
    total_ms = 0.0

    for s in DEMO_SCENARIOS:
        exp = EXPECTATIONS.get(s.id)
        start = time.perf_counter()
        n_out = neural.process(s.request_text)
        g_out = governor.evaluate(n_out["extraction"])
        parsed = _parse_context(s.request_text, n_out)
        d_out = decision.evaluate(n_out, g_out, {}, parsed)
        elapsed_ms = (time.perf_counter() - start) * 1000.0
        total_ms += elapsed_ms

        extraction_score = _field_accuracy(n_out["extraction"], exp) if exp else 0.0
        total_field_score += extraction_score

        rule_map = {r.get("rule_id"): r.get("status") for r in g_out.get("rules", [])}
        if exp:
            for rid, expected_status in exp.rule_expectations.items():
                total_rule_checks += 1
                if rule_map.get(rid) == expected_status:
                    passed_rule_checks += 1

        decision_ok = d_out.get("decision") == s.expected_outcome
        if decision_ok:
            consistent_decisions += 1

        rows.append(
            {
                "scenario": s.title,
                "expected": s.expected_outcome,
                "actual": d_out.get("decision"),
                "status": "PASS" if decision_ok else "FAIL",
                "extraction_score_pct": round(extraction_score * 100, 1),
                "rules_matched": (
                    sum(
                        1
                        for rid, expected_status in (exp.rule_expectations.items() if exp else [])
                        if rule_map.get(rid) == expected_status
                    )
                ),
                "rules_total": len(exp.rule_expectations) if exp else 0,
                "processing_ms": round(elapsed_ms, 2),
            }
        )

    total = len(DEMO_SCENARIOS)
    successful = sum(1 for r in rows if r["status"] == "PASS")
    failed = total - successful

    extraction_acc = round((total_field_score / total) * 100, 2) if total else 0.0
    rule_acc = round((passed_rule_checks / total_rule_checks) * 100, 2) if total_rule_checks else 0.0
    consistency = round((consistent_decisions / total) * 100, 2) if total else 0.0
    avg_ms = round(total_ms / total, 2) if total else 0.0

    metric_rows = [
        {"metric": "Extraction Accuracy", "score": extraction_acc},
        {"metric": "Rule Validation Accuracy", "score": rule_acc},
        {"metric": "Decision Consistency", "score": consistency},
    ]
    timing_rows = [{"metric": "Average Processing Time (ms)", "score": avg_ms}]

    return {
        "summary": {
            "total_scenarios": total,
            "successful_validations": successful,
            "failed_cases": failed,
            "extraction_accuracy": extraction_acc,
            "rule_validation_accuracy": rule_acc,
            "decision_consistency": consistency,
            "avg_processing_time_ms": avg_ms,
        },
        "scenario_rows": rows,
        "metric_rows": metric_rows,
        "timing_rows": timing_rows,
    }

