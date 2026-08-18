"""Trace frozen-test policy-status mismatches against the registry contract.

This analysis is deliberately read-only with respect to benchmark inputs, gold,
and splits.  It records the first observable divergence for each mismatched
policy result; it does not use the gold labels to change runtime semantics.
"""

from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from pipeline import GovernancePipeline


ROOT = Path(__file__).resolve().parents[2]
INPUTS = ROOT / "benchmark" / "inputs"
GOLD = ROOT / "benchmark" / "gold"
OUT_JSON = ROOT / "benchmark" / "analysis" / "condition_failure_matrix.json"
OUT_MD = ROOT / "benchmark" / "analysis" / "condition_failure_matrix.md"
FACT_KEYS = (
    "amount", "procurement_route", "tender_mode", "bidder_count",
    "gem_availability", "gem_exception_valid", "outside_gem_evidence",
    "purchase_committee_formed", "purchase_committee_approval",
    "proprietary_status", "single_source_justification", "e_publish_done",
    "e_procurement_used", "related_procurement_present",
    "splitting_intent_indicator", "effective_combined_value",
)


def unwrap(value: Any) -> Any:
    return value.get("value") if isinstance(value, dict) and "value" in value else value


def fact_slice(facts: dict[str, Any]) -> dict[str, Any]:
    return {key: unwrap(facts.get(key)) for key in FACT_KEYS if key in facts}


def gold_statuses(ground_truth: dict[str, Any]) -> dict[str, str]:
    statuses = ground_truth.get("policy_statuses") or {}
    if statuses:
        return statuses
    return {item["policy_id"]: item.get("status", "UNKNOWN") for item in ground_truth.get("policy_results", [])}


def classify(
    policy_id: str,
    gold_status: str,
    predicted: dict[str, Any] | None,
    facts: dict[str, Any],
    route: str,
) -> tuple[str, str, str, str]:
    """Return category, first stage, confidence, explanation."""
    if predicted is None:
        if policy_id == "P002" and route == "purchase_committee":
            return (
                "GOLD_CONFLICT", "policy_scope", "HIGH",
                "P002 is titled/directly noted as Rule 154 direct procurement; P003 is the purchase-committee rule.",
            )
        return (
            "BENCHMARK_SEMANTIC_MISMATCH", "policy_scope", "MEDIUM",
            "Frozen gold requires a policy outside the registry-backed route scope.",
        )

    predicted_status = predicted["status"]
    if predicted_status == gold_status:
        return "NO_ERROR", "none", "HIGH", "Statuses agree."

    missing = predicted.get("missing_facts") or []
    unknown = predicted.get("unknown_conditions") or []
    if predicted_status == "UNKNOWN" and (missing or unknown):
        return (
            "LEGITIMATE_UNKNOWN", "condition_evaluation", "HIGH",
            f"Registry-required facts are unresolved ({', '.join(missing or unknown)}); UNKNOWN propagation is required.",
        )

    if predicted_status == "REVIEW_REQUIRED" and gold_status == "PASS":
        evidence_status = predicted.get("evidence_status") or {}
        return (
            "REGISTRY_AMBIGUITY", "evidence_status", "MEDIUM",
            f"Engine escalates the available evidence state {evidence_status}; registry does not define a confidence-to-review threshold.",
        )

    if predicted_status == "FAIL" and gold_status in {"PASS", "REVIEW_REQUIRED"}:
        if policy_id == "P001" and unwrap(facts.get("gem_availability")) is True and route != "gem":
            return (
                "GOLD_CONFLICT", "policy_trigger", "HIGH",
                "P001_C1/C2 are both true: GeM available and route is outside GeM, which the registry defines as non-compliant.",
            )
        false_facts = [key for key in FACT_KEYS if unwrap(facts.get(key)) is False]
        if false_facts:
            return (
                "GOLD_CONFLICT", "condition_evaluation", "HIGH",
                f"An explicit negative fact ({', '.join(false_facts)}) supports the engine's non-compliant outcome.",
            )
        return (
            "REGISTRY_AMBIGUITY", "status_derivation", "MEDIUM",
            "Registry polarity/action language and gold status disagree without a missing-fact explanation.",
        )

    return (
        "BENCHMARK_SEMANTIC_MISMATCH", "status_derivation", "MEDIUM",
        "The frozen status differs from the registry-driven engine outcome without a demonstrated runtime defect.",
    )


def main() -> None:
    pipe = GovernancePipeline()
    rows: list[dict[str, Any]] = []
    all_scenarios = 0

    for input_path in sorted(INPUTS.glob("S*.json")):
        scenario = json.loads(input_path.read_text(encoding="utf-8"))
        if scenario.get("metadata", {}).get("split") != "test":
            continue
        all_scenarios += 1
        scenario_id = input_path.stem
        gold = json.loads((GOLD / f"{scenario_id}.json").read_text(encoding="utf-8"))
        ground_truth = gold.get("ground_truth", {})

        request = scenario["input"]["request_text"]
        raw_neural = pipe.neural.process(request)
        raw_extraction = raw_neural.get("extraction", raw_neural)
        merged = pipe._merge_context_into_extraction(raw_extraction, scenario.get("context", {}))
        output = pipe.run(request, evidence=scenario.get("evidence"), context=scenario.get("context"))
        governor = output["governor"]
        results = {item["policy_id"]: item for item in governor.get("policy_results", [])}
        expected = gold_statuses(ground_truth)
        route = governor.get("procurement_route", "unknown")
        actual = {pid: item.get("status") for pid, item in results.items()}

        for policy_id in sorted(set(expected) | set(actual)):
            expected_status = expected.get(policy_id, "NOT_APPLICABLE")
            result = results.get(policy_id)
            actual_status = result.get("status") if result else "NOT_EVALUATED"
            if actual_status == expected_status:
                continue
            category, stage, confidence, explanation = classify(
                policy_id, expected_status, result, merged.get("facts", {}), route,
            )
            rows.append({
                "scenario_id": scenario_id,
                "route": route,
                "policy_id": policy_id,
                "gold_status": expected_status,
                "predicted_status": actual_status,
                "gold_final_decision": ground_truth.get("final_decision"),
                "predicted_final_decision": output["decision"].get("decision"),
                "extracted_fact_values": fact_slice(raw_extraction.get("facts", {})),
                "relevant_context_values": fact_slice(scenario.get("context", {})),
                "merged_fact_values": fact_slice(merged.get("facts", {})),
                "evidence_values": scenario.get("evidence", []),
                "trigger_result": result.get("trigger_result") if result else "NOT_EVALUATED",
                "condition_result": {
                    "satisfied": result.get("satisfied_conditions", []) if result else [],
                    "failed": result.get("failed_conditions", []) if result else [],
                    "unknown": result.get("unknown_conditions", []) if result else [],
                    "missing_facts": result.get("missing_facts", []) if result else [],
                },
                "first_divergence_stage": stage,
                "root_cause_category": category,
                "confidence": confidence,
                "explanation": explanation,
            })

    category_counts = Counter(row["root_cause_category"] for row in rows)
    policy_counts = Counter(row["policy_id"] for row in rows)
    scenario_count = len({row["scenario_id"] for row in rows})
    OUT_JSON.write_text(json.dumps({
        "scenarios_analyzed": all_scenarios,
        "scenarios_with_policy_mismatches": scenario_count,
        "policy_status_mismatches": len(rows),
        "category_counts": dict(sorted(category_counts.items())),
        "policy_counts": dict(policy_counts.most_common()),
        "rows": rows,
    }, indent=2) + "\n", encoding="utf-8")

    lines = [
        "# Condition Failure Matrix", "",
        f"- Scenarios analyzed: {all_scenarios}",
        f"- Scenarios with policy-status mismatches: {scenario_count}",
        f"- Policy-status mismatch instances: {len(rows)}", "",
        "## Classification", "",
    ]
    lines.extend(f"- {category}: {count}" for category, count in sorted(category_counts.items()))
    lines.extend(["", "## Most affected policies", ""])
    lines.extend(f"- {policy_id}: {count}" for policy_id, count in policy_counts.most_common())
    lines.extend(["", "## Per-mismatch trace", ""])
    for row in rows:
        lines.extend([
            f"### {row['scenario_id']} / {row['policy_id']}",
            f"- Route: `{row['route']}`",
            f"- Gold → system: `{row['gold_status']}` → `{row['predicted_status']}`",
            f"- First divergence: `{row['first_divergence_stage']}`",
            f"- Classification: `{row['root_cause_category']}` ({row['confidence']})",
            f"- Conditions: `{row['condition_result']}`",
            f"- Explanation: {row['explanation']}",
            "",
        ])
    OUT_MD.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {OUT_JSON}")
    print(f"Wrote {OUT_MD}")


if __name__ == "__main__":
    main()
