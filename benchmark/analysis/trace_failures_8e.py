#!/usr/bin/env python3
"""
Phase 8E-C: Trace Representative Failures

Select key failing scenarios and trace through pipeline to identify
where the system diverges from gold expectations.
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from pipeline import GovernancePipeline
from policy.engine.registry_loader import get_policy


def trace_scenario(scenario_id: str, pipeline: GovernancePipeline, repo_root: str = "."):
    """Trace a single scenario through the pipeline."""
    inputs_dir = Path(repo_root) / "benchmark/inputs"
    gold_dir = Path(repo_root) / "benchmark/gold"
    
    # Load input and gold
    with open(inputs_dir / f"{scenario_id}.json") as f:
        input_data = json.load(f)
    with open(gold_dir / f"{scenario_id}.json") as f:
        gold_data = json.load(f)
    
    # Run pipeline
    req_text = input_data.get("input", {}).get("request_text", "")
    context = input_data.get("context", {})
    evidence = input_data.get("evidence", [])
    
    output = pipeline.run(req_text, evidence=evidence, context=context)
    
    # Extract data
    trace = {
        "scenario_id": scenario_id,
        "request_text": req_text[:300],
        "context": context,
        "extracted_facts": output.get("neural", {}).get("extraction", {}),
        "route": {
            "predicted": output.get("decision", {}).get("procurement_route"),
            "gold": gold_data.get("ground_truth", {}).get("procurement_route"),
        },
        "decision": {
            "predicted": output.get("decision", {}).get("decision"),
            "gold": gold_data.get("ground_truth", {}).get("final_decision"),
        },
        "policies": {},
    }
    
    # Trace policy evaluation
    gov_out = output.get("governor", {})
    gold_policies = gold_data.get("ground_truth", {}).get("policy_statuses", {})
    pred_policies = {p.get("policy_id"): p.get("status") for p in gov_out.get("policy_results", []) if p.get("policy_id")}
    
    # For each policy in either gold or prediction
    all_pids = set(gold_policies.keys()) | set(pred_policies.keys())
    for pid in sorted(all_pids):
        policy_def = get_policy(pid)
        gold_status = gold_policies.get(pid)
        pred_status = pred_policies.get(pid)
        
        # Find policy result in governor output
        policy_result = {}
        for p in gov_out.get("policy_results", []):
            if p.get("policy_id") == pid:
                policy_result = p
                break
        
        trace["policies"][pid] = {
            "gold_status": gold_status,
            "predicted_status": pred_status,
            "trigger_result": policy_result.get("trigger_result"),
            "satisfied_conditions": policy_result.get("satisfied_conditions", []),
            "failed_conditions": policy_result.get("failed_conditions", []),
            "unknown_conditions": policy_result.get("unknown_conditions", []),
            "missing_facts": policy_result.get("missing_facts", []),
            "evidence_status": policy_result.get("evidence_status", {}),
            "explanation": policy_result.get("explanation", "")[:200],
            "policy_title": policy_def.get("title") if policy_def else "UNKNOWN",
        }
    
    return trace


def main():
    """Trace representative failures."""
    repo_root = "/Users/kaloha/Desktop/Hybrid Neuro-Symbolic Multi-Agent framework for Auditable Autonomous Governance"
    
    # Load error inventory to find representative failures
    with open(f"{repo_root}/benchmark/analysis/phase8e_policy_error_inventory.json") as f:
        inv = json.load(f)
    
    # Select representative scenarios
    scenarios_to_trace = []
    
    # Find P003 failures
    if "P003" in inv["per_policy_metrics"]:
        p003_errors = inv["per_policy_metrics"]["P003"]["error_scenarios"][:3]
        scenarios_to_trace.extend(p003_errors)
    
    # Find P007 failures
    if "P007" in inv["per_policy_metrics"]:
        p007_errors = inv["per_policy_metrics"]["P007"]["error_scenarios"][:3]
        scenarios_to_trace.extend(p007_errors)
    
    # Find P005 failures
    if "P005" in inv["per_policy_metrics"]:
        p005_errors = inv["per_policy_metrics"]["P005"]["error_scenarios"][:3]
        scenarios_to_trace.extend(p005_errors)
    
    # Find P009/P010 failures
    p009_p010 = []
    if "P009" in inv["per_policy_metrics"]:
        p009_p010.extend(inv["per_policy_metrics"]["P009"]["error_scenarios"][:2])
    if "P010" in inv["per_policy_metrics"]:
        p009_p010.extend(inv["per_policy_metrics"]["P010"]["error_scenarios"][:2])
    scenarios_to_trace.extend(p009_p010)
    
    # Get a few more diverse failures
    other_failures = []
    for error in inv["error_inventory"]["errors"][:3]:
        if error["scenario_id"] not in scenarios_to_trace:
            other_failures.append(error["scenario_id"])
    scenarios_to_trace.extend(other_failures)
    
    # Remove duplicates and limit
    scenarios_to_trace = list(dict.fromkeys(scenarios_to_trace))[:15]
    
    print(f"Tracing {len(scenarios_to_trace)} representative failures...")
    
    pipeline = GovernancePipeline()
    traces = []
    
    for sid in scenarios_to_trace:
        print(f"  Tracing {sid}...")
        trace = trace_scenario(sid, pipeline, repo_root)
        traces.append(trace)
    
    # Save traces
    output = {
        "timestamp": "2026-08-18",
        "scenarios_traced": len(traces),
        "traces": traces,
    }
    
    output_file = f"{repo_root}/benchmark/analysis/phase8e_failure_traces.json"
    with open(output_file, "w") as f:
        json.dump(output, f, indent=2)
    print(f"✅ Saved: {output_file}")
    
    # Generate markdown summary
    md = _generate_markdown(traces)
    md_file = f"{repo_root}/benchmark/analysis/phase8e_failure_traces.md"
    with open(md_file, "w") as f:
        f.write(md)
    print(f"✅ Saved: {md_file}")
    
    print("\n✅ Phase 8E-C complete")


def _generate_markdown(traces: list) -> str:
    """Generate markdown trace summary."""
    content = """# Phase 8E-C: Failure Traces

## Executive Summary

Representative failure scenarios traced through the pipeline to identify
semantic divergence points.

"""
    
    for trace in traces:
        content += f"""## Scenario {trace['scenario_id']}

**Request:** {trace['request_text']}

**Context:** {json.dumps(trace['context'], indent=2)}

**Route:** {trace['route']['gold']} → {trace['route']['predicted']}  
**Decision:** {trace['decision']['gold']} → {trace['decision']['predicted']}

### Policy Evaluation

"""
        
        for pid in sorted(trace["policies"].keys()):
            p = trace["policies"][pid]
            content += f"""#### {pid}: {p['policy_title']}

| Aspect | Value |
|--------|-------|
| Gold Status | {p['gold_status']} |
| Predicted Status | {p['predicted_status']} |
| Trigger Result | {p['trigger_result']} |
| Satisfied Conditions | {', '.join(p['satisfied_conditions']) or 'None'} |
| Failed Conditions | {', '.join(p['failed_conditions']) or 'None'} |
| Unknown Conditions | {', '.join(p['unknown_conditions']) or 'None'} |
| Missing Facts | {', '.join(p['missing_facts']) or 'None'} |
| Explanation | {p['explanation']} |

"""
        
        content += "\n---\n\n"
    
    return content


if __name__ == "__main__":
    main()
