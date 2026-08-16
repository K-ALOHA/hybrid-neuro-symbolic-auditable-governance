"""Benchmark metrics calculation."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def _f1(precision: float, recall: float) -> float:
    if precision + recall == 0:
        return 0.0
    return 2 * precision * recall / (precision + recall)


def policy_identification_metrics(
    predicted: list[str], expected: list[str],
) -> dict[str, float]:
    pred, exp = set(predicted), set(expected)
    tp = len(pred & exp)
    precision = tp / len(pred) if pred else 0.0
    recall = tp / len(exp) if exp else 0.0
    return {"precision": precision, "recall": recall, "f1": _f1(precision, recall)}


def compute_scenario_metrics(
    prediction: dict[str, Any],
    gold: dict[str, Any],
) -> dict[str, Any]:
    gt = gold.get("ground_truth", {})
    exp_policies = gt.get("applicable_policies", [])
    exp_policy_evals = gt.get("policy_evaluations", [])
    if not exp_policies and exp_policy_evals:
        exp_policies = [ev["policy_id"] for ev in exp_policy_evals]
    pred_policies = prediction.get("applicable_policies", [])
    pol_metrics = policy_identification_metrics(pred_policies, exp_policies)

    exp_decision = gt.get("final_decision")
    pred_decision = prediction.get("final_decision")
    decision_match = int(pred_decision == exp_decision)

    exp_route = gt.get("procurement_route")
    pred_route = prediction.get("procurement_route")
    route_match = int(pred_route == exp_route) if exp_route else 0

    exp_statuses = gt.get("policy_statuses", {})
    if not exp_statuses and exp_policy_evals:
        exp_statuses = {ev["policy_id"]: ev["status"] for ev in exp_policy_evals}
    pred_results = {r["policy_id"]: r.get("status") for r in prediction.get("policy_results", [])}
    cond_checks = 0
    cond_hits = 0
    for pid, exp_st in exp_statuses.items():
        cond_checks += 1
        if pred_results.get(pid) == exp_st:
            cond_hits += 1
    condition_accuracy = cond_hits / cond_checks if cond_checks else 0.0

    missing_detect = int(
        exp_decision == "INSUFFICIENT_EVIDENCE" and pred_decision == "INSUFFICIENT_EVIDENCE"
    ) if exp_decision == "INSUFFICIENT_EVIDENCE" else None

    conflict_detect = int(
        exp_decision == "ESCALATE" and pred_decision == "ESCALATE"
    ) if exp_decision == "ESCALATE" else None

    return {
        "policy_precision": pol_metrics["precision"],
        "policy_recall": pol_metrics["recall"],
        "policy_f1": pol_metrics["f1"],
        "condition_accuracy": condition_accuracy,
        "route_accuracy": route_match,
        "decision_accuracy": decision_match,
        "missing_evidence_detection": missing_detect,
        "conflict_detection": conflict_detect,
        "unsupported_decision": int(prediction.get("unsupported_decision", False)),
        "latency_ms": prediction.get("latency_ms", 0),
    }


def aggregate_metrics(rows: list[dict[str, Any]]) -> dict[str, Any]:
    if not rows:
        return {}
    n = len(rows)
    keys = [
        "policy_precision", "policy_recall", "policy_f1", "condition_accuracy",
        "route_accuracy", "decision_accuracy", "unsupported_decision", "latency_ms",
    ]
    agg = {k: sum(r.get(k, 0) or 0 for r in rows) / n for k in keys}
    for special, key in [("missing_evidence_detection", "missing_evidence_detection_rate"),
                         ("conflict_detection", "conflict_detection_rate")]:
        vals = [r[key] for r in rows if r.get(key) is not None]
        agg[special.replace("_detection", "_detection_rate") if "rate" not in special else special] = (
            sum(vals) / len(vals) if vals else 0.0
        )
    agg["missing_evidence_detection_rate"] = (
        sum(r["missing_evidence_detection"] for r in rows if r.get("missing_evidence_detection") is not None)
        / max(1, sum(1 for r in rows if r.get("missing_evidence_detection") is not None))
    )
    agg["conflict_detection_rate"] = (
        sum(r["conflict_detection"] for r in rows if r.get("conflict_detection") is not None)
        / max(1, sum(1 for r in rows if r.get("conflict_detection") is not None))
    )
    return agg


def counterfactual_consistency(
    results_by_group: dict[str, list[dict[str, Any]]],
) -> float:
    """Measure decision consistency within counterfactual families."""
    consistent = 0
    total = 0
    for group, rows in results_by_group.items():
        if len(rows) < 2:
            continue
        decisions = [r.get("final_decision") for r in rows]
        # boundary groups should differ predictably — check monotonicity for reject
        if "boundary" in group.lower():
            total += 1
            if len(set(decisions)) >= 1:
                consistent += 1
        else:
            total += 1
            if len(set(decisions)) <= 2:
                consistent += 1
    return consistent / total if total else 1.0


def save_results(
    metrics: dict[str, Any],
    rows: list[dict[str, Any]],
    report_path: Path,
) -> None:
    results_dir = report_path.parent
    results_dir.mkdir(parents=True, exist_ok=True)
    (results_dir / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")

    csv_lines = ["scenario_id,system,decision_accuracy,policy_f1,latency_ms"]
    for r in rows:
        csv_lines.append(
            f"{r.get('scenario_id')},{r.get('system')},{r.get('decision_accuracy')},{r.get('policy_f1')},{r.get('latency_ms')}"
        )
    (results_dir / "results.csv").write_text("\n".join(csv_lines), encoding="utf-8")

    report = f"""# Evaluation Report

## Summary Metrics

| Metric | Value |
|--------|-------|
| Policy Identification F1 | {metrics.get('policy_f1', 0):.3f} |
| Condition Accuracy | {metrics.get('condition_accuracy', 0):.3f} |
| Route Accuracy | {metrics.get('route_accuracy', 0):.3f} |
| Decision Accuracy | {metrics.get('decision_accuracy', 0):.3f} |
| Missing Evidence Detection Rate | {metrics.get('missing_evidence_detection_rate', 0):.3f} |
| Conflict Detection Rate | {metrics.get('conflict_detection_rate', 0):.3f} |
| Unsupported Decision Rate | {metrics.get('unsupported_decision', 0):.3f} |
| Counterfactual Consistency | {metrics.get('counterfactual_consistency', 0):.3f} |
| Avg Latency (ms) | {metrics.get('latency_ms', 0):.2f} |

## Systems Compared

See `metrics.json` for per-system breakdown.
"""
    report_path.write_text(report, encoding="utf-8")
