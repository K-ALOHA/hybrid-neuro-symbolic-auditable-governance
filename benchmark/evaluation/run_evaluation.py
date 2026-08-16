#!/usr/bin/env python3
"""Run benchmark evaluation across all baselines."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT.parent))

from benchmark.evaluation.baselines import get_all_baselines
from benchmark.evaluation.metrics import (
    aggregate_metrics,
    compute_scenario_metrics,
    counterfactual_consistency,
    save_results,
)


def load_scenarios(split: str | None = None) -> list[tuple[dict, dict]]:
    inputs_dir = ROOT / "inputs"
    gold_dir = ROOT / "gold"
    pairs = []
    for inp_path in sorted(inputs_dir.glob("S*.json")):
        sid = inp_path.stem
        inp = json.loads(inp_path.read_text(encoding="utf-8"))
        gold_path = gold_dir / f"{sid}.json"
        if not gold_path.exists():
            continue
        gold = json.loads(gold_path.read_text(encoding="utf-8"))
        if split and inp.get("metadata", {}).get("split") != split:
            continue
        pairs.append((inp, gold))
    return pairs


def run_evaluation(split: str | None = None) -> dict:
    scenarios = load_scenarios(split)
    if not scenarios:
        raise RuntimeError("No scenarios found. Run: python benchmark/generate_scenarios.py")

    baselines = get_all_baselines()
    all_rows: list[dict] = []
    system_metrics: dict[str, list[dict]] = {b.name: [] for b in baselines}
    groups: dict[str, list[dict]] = {}

    for inp, gold in scenarios:
        sid = inp["scenario_id"]
        grp = inp.get("metadata", {}).get("counterfactual_group", "default")
        for baseline in baselines:
            pred = baseline.evaluate(inp)
            m = compute_scenario_metrics(pred, gold)
            row = {"scenario_id": sid, "system": baseline.name, **m, "final_decision": pred.get("final_decision")}
            all_rows.append(row)
            system_metrics[baseline.name].append(m)
            groups.setdefault(f"{baseline.name}:{grp}", []).append(pred)

    results = {}
    for name, rows in system_metrics.items():
        agg = aggregate_metrics(rows)
        cf_groups = {k.split(":", 1)[1]: v for k, v in groups.items() if k.startswith(name + ":")}
        agg["counterfactual_consistency"] = counterfactual_consistency(cf_groups)
        results[name] = agg

    out_dir = ROOT / "results"
    save_results(
        {"systems": results, "total_scenarios": len(scenarios)},
        all_rows,
        out_dir / "evaluation_report.md",
    )
    (out_dir / "metrics.json").write_text(json.dumps({"systems": results}, indent=2), encoding="utf-8")
    return {"systems": results, "rows": all_rows, "total": len(scenarios)}


if __name__ == "__main__":
    split_arg = sys.argv[1] if len(sys.argv) > 1 else None
    result = run_evaluation(split_arg)
    print(json.dumps(result["systems"], indent=2))
