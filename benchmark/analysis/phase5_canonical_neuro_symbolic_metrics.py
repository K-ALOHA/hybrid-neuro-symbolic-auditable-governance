"""Run the Neuro-Symbolic slice of the canonical test evaluation with context."""

from __future__ import annotations

import json
import time
from pathlib import Path

from benchmark.evaluation.metrics import aggregate_metrics, compute_scenario_metrics
from pipeline import GovernancePipeline


ROOT = Path(__file__).resolve().parents[2]


def main() -> None:
    pipe = GovernancePipeline()
    rows = []
    for input_path in sorted((ROOT / "benchmark" / "inputs").glob("S*.json")):
        scenario = json.loads(input_path.read_text(encoding="utf-8"))
        if scenario.get("metadata", {}).get("split") != "test":
            continue
        gold = json.loads((ROOT / "benchmark" / "gold" / input_path.name).read_text(encoding="utf-8"))
        started = time.perf_counter()
        output = pipe.run(
            scenario["input"]["request_text"],
            evidence=scenario.get("evidence"),
            context=scenario.get("context"),
        )
        governor = output["governor"]
        decision = output["decision"]
        rows.append(compute_scenario_metrics({
            "applicable_policies": governor.get("applicable_policies", []),
            "procurement_route": decision.get("procurement_route") or governor.get("procurement_route"),
            "final_decision": decision.get("decision"),
            "policy_results": governor.get("policy_results", []),
            "latency_ms": (time.perf_counter() - started) * 1000,
            "unsupported_decision": False,
        }, gold))
    result = aggregate_metrics(rows)
    output_path = ROOT / "benchmark" / "analysis" / "phase5_canonical_neuro_symbolic_metrics.json"
    output_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
