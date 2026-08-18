#!/usr/bin/env python3
"""
Phase 8E-A: Baseline Error Inventory

Extract all incorrect test scenarios from canonical evaluator results.
Group by policy, compute confusion matrices, and identify systematic errors.
"""

import json
import sys
from collections import defaultdict
from pathlib import Path
from dataclasses import dataclass, asdict

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from pipeline import GovernancePipeline


@dataclass
class ErrorRecord:
    """Single error scenario record."""
    scenario_id: str
    gold_decision: str
    predicted_decision: str
    gold_route: str
    predicted_route: str
    gold_policy_statuses: dict
    predicted_policy_statuses: dict
    request_text: str
    context: dict
    evidence: list
    error_type: str  # decision, route, policy, multiple


class ErrorInventory:
    """Build comprehensive error inventory from canonical results."""
    
    @staticmethod
    def _normalize_status_key(status: str) -> str:
        """Convert status to lowercase normalized key."""
        return status.replace("_", "").lower()
    
    def __init__(self, repo_root: str = "."):
        self.repo_root = Path(repo_root)
        self.pipeline = GovernancePipeline()
        self.errors: list[ErrorRecord] = []
        self.policy_errors = defaultdict(lambda: {
            "total": 0,
            "gold_pass": 0,
            "gold_fail": 0,
            "gold_unknown": 0,
            "gold_reviewrequired": 0,
            "gold_notapplicable": 0,
            "pred_pass": 0,
            "pred_fail": 0,
            "pred_unknown": 0,
            "pred_reviewrequired": 0,
            "pred_notapplicable": 0,
            "pred_none": 0,
            "confusion": defaultdict(int),
            "error_scenarios": [],
        })

    def load_canonical_results(self) -> list[dict]:
        """Load canonical evaluation results."""
        results_file = self.repo_root / "benchmark/analysis/canonical_evaluation_run1.json"
        with open(results_file) as f:
            return json.load(f)["evaluations"]

    def load_scenario_inputs(self, scenario_id: str) -> dict:
        """Load input scenario."""
        input_file = self.repo_root / "benchmark/inputs" / f"{scenario_id}.json"
        with open(input_file) as f:
            return json.load(f)

    def enrich_error_record(self, canonical_eval: dict) -> ErrorRecord:
        """Enrich error record with additional context."""
        sid = canonical_eval["scenario_id"]
        input_scenario = self.load_scenario_inputs(sid)
        
        req_text = input_scenario.get("input", {}).get("request_text", "")
        context = input_scenario.get("context", {})
        evidence = input_scenario.get("evidence", [])
        
        # Run pipeline to get extracted facts
        try:
            output = self.pipeline.run(req_text, evidence=evidence, context=context)
            extracted_facts = output.get("neural", {}).get("extraction", {}).get("facts", {})
        except Exception as e:
            extracted_facts = {}
        
        return ErrorRecord(
            scenario_id=sid,
            gold_decision=canonical_eval["gold_decision"],
            predicted_decision=canonical_eval["predicted_decision"],
            gold_route=canonical_eval["gold_route"],
            predicted_route=canonical_eval["predicted_route"],
            gold_policy_statuses=canonical_eval["gold_policies"],
            predicted_policy_statuses=canonical_eval["predicted_policies"],
            request_text=req_text,
            context=context,
            evidence=evidence,
            error_type=canonical_eval.get("error_type", "unknown"),
        )

    def build_inventory(self):
        """Build complete error inventory."""
        print("Loading canonical results...")
        canonical_evals = self.load_canonical_results()
        
        print("Extracting incorrect scenarios...")
        for eval_rec in canonical_evals:
            # Only process mismatches
            if eval_rec["decision_match"]:
                continue
            
            print(f"  Enriching {eval_rec['scenario_id']}...")
            error_record = self.enrich_error_record(eval_rec)
            self.errors.append(error_record)
            
            # Update policy-level statistics
            for pid, gold_status in error_record.gold_policy_statuses.items():
                pred_status = error_record.predicted_policy_statuses.get(pid)
                
                self.policy_errors[pid]["total"] += 1
                gold_key = "gold_" + self._normalize_status_key(gold_status)
                self.policy_errors[pid][gold_key] += 1
                pred_key = "pred_" + (self._normalize_status_key(pred_status) if pred_status else "none")
                self.policy_errors[pid][pred_key] += 1
                self.policy_errors[pid]["confusion"][(gold_status, pred_status or "MISSING")] += 1
                self.policy_errors[pid]["error_scenarios"].append(error_record.scenario_id)
            
            # Check for policies in predictions but not in gold
            for pid, pred_status in error_record.predicted_policy_statuses.items():
                if pid not in error_record.gold_policy_statuses:
                    self.policy_errors[pid]["total"] += 1
                    pred_key = "pred_" + self._normalize_status_key(pred_status)
                    self.policy_errors[pid][pred_key] += 1
                    self.policy_errors[pid]["confusion"][("MISSING", pred_status)] += 1
                    self.policy_errors[pid]["error_scenarios"].append(error_record.scenario_id)

    def compute_per_policy_metrics(self):
        """Compute precision, recall, F1 for each policy."""
        metrics = {}
        
        for pid, stats in self.policy_errors.items():
            confusion = stats["confusion"]
            
            # Compute TP, FP, FN for PASS
            tp_pass = confusion[("PASS", "PASS")]
            fp_pass = confusion[("FAIL", "PASS")] + confusion[("UNKNOWN", "PASS")] + confusion[("REVIEW_REQUIRED", "PASS")] + confusion[("MISSING", "PASS")]
            fn_pass = confusion[("PASS", "FAIL")] + confusion[("PASS", "UNKNOWN")] + confusion[("PASS", "REVIEW_REQUIRED")] + confusion[("PASS", "MISSING")]
            
            precision_pass = tp_pass / (tp_pass + fp_pass) if (tp_pass + fp_pass) > 0 else 0
            recall_pass = tp_pass / (tp_pass + fn_pass) if (tp_pass + fn_pass) > 0 else 0
            f1_pass = 2 * (precision_pass * recall_pass) / (precision_pass + recall_pass) if (precision_pass + recall_pass) > 0 else 0
            
            # Compute per-class F1 scores (macro average)
            per_class_f1 = {}
            for status in ["PASS", "FAIL", "UNKNOWN", "REVIEW_REQUIRED"]:
                tp = confusion[(status, status)]
                fp = sum(v for (g, p), v in confusion.items() if g != status and p == status)
                fn = sum(v for (g, p), v in confusion.items() if g == status and p != status)
                
                prec = tp / (tp + fp) if (tp + fp) > 0 else 0
                rec = tp / (tp + fn) if (tp + fn) > 0 else 0
                f1 = 2 * (prec * rec) / (prec + rec) if (prec + rec) > 0 else 0
                per_class_f1[status] = f1
            
            # Macro F1
            valid_statuses = [s for s in ["PASS", "FAIL", "UNKNOWN", "REVIEW_REQUIRED"] if any(confusion.get((s, p), 0) for p in ["PASS", "FAIL", "UNKNOWN", "REVIEW_REQUIRED", "MISSING"])]
            macro_f1 = sum(per_class_f1[s] for s in valid_statuses) / len(valid_statuses) if valid_statuses else 0
            
            metrics[pid] = {
                "total_evaluations": stats["total"],
                "gold_distribution": {
                    "PASS": stats["gold_pass"],
                    "FAIL": stats["gold_fail"],
                    "UNKNOWN": stats["gold_unknown"],
                    "REVIEW_REQUIRED": stats["gold_reviewrequired"],
                    "NOT_APPLICABLE": stats["gold_notapplicable"],
                },
                "predicted_distribution": {
                    "PASS": stats["pred_pass"],
                    "FAIL": stats["pred_fail"],
                    "UNKNOWN": stats["pred_unknown"],
                    "REVIEW_REQUIRED": stats["pred_reviewrequired"],
                    "NOT_APPLICABLE": stats["pred_notapplicable"],
                },
                "confusion_matrix": {str(k): v for k, v in stats["confusion"].items()},
                "per_class_f1": per_class_f1,
                "macro_f1": macro_f1,
                "f1_pass": f1_pass,
                "precision_pass": precision_pass,
                "recall_pass": recall_pass,
                "error_scenarios": sorted(set(stats["error_scenarios"])),
                "error_count": len(set(stats["error_scenarios"])),
            }
        
        return metrics

    def save_results(self):
        """Save inventory to JSON and markdown."""
        print(f"\nError inventory complete: {len(self.errors)} incorrect scenarios")
        
        # Prepare JSON
        metrics = self.compute_per_policy_metrics()
        
        json_output = {
            "timestamp": "2026-08-18",
            "canonical_baseline": {
                "test_scenarios": 73,
                "decision_accuracy": 0.1781,
                "policy_f1": 0.3195,
                "route_accuracy": 1.0,
            },
            "error_inventory": {
                "total_incorrect": len(self.errors),
                "errors": [
                    {
                        "scenario_id": e.scenario_id,
                        "gold_decision": e.gold_decision,
                        "predicted_decision": e.predicted_decision,
                        "gold_route": e.gold_route,
                        "predicted_route": e.predicted_route,
                        "gold_policies": e.gold_policy_statuses,
                        "predicted_policies": e.predicted_policy_statuses,
                        "error_type": e.error_type,
                        "request_text": e.request_text[:200],  # Truncate for size
                    }
                    for e in sorted(self.errors, key=lambda x: x.scenario_id)
                ],
            },
            "per_policy_metrics": metrics,
        }
        
        # Save JSON
        json_file = self.repo_root / "benchmark/analysis/phase8e_policy_error_inventory.json"
        with open(json_file, "w") as f:
            json.dump(json_output, f, indent=2)
        print(f"✅ Saved: {json_file}")
        
        # Generate markdown
        md_content = self._generate_markdown(metrics, json_output)
        md_file = self.repo_root / "benchmark/analysis/phase8e_policy_error_inventory.md"
        with open(md_file, "w") as f:
            f.write(md_content)
        print(f"✅ Saved: {md_file}")
        
        return json_output, md_content

    def _generate_markdown(self, metrics, json_output) -> str:
        """Generate markdown report."""
        content = f"""# Phase 8E-A: Policy Error Inventory

**Canonical Baseline:**
- Test scenarios: 73
- Decision accuracy: 17.81%
- Policy F1: 31.95%
- Route accuracy: 100%

**Error Summary:**
- Total incorrect scenarios: {json_output['error_inventory']['total_incorrect']}
- Percentage: {100 * json_output['error_inventory']['total_incorrect'] / 73:.1f}%

---

## Per-Policy Metrics

"""
        
        for policy_id in sorted(metrics.keys()):
            m = metrics[policy_id]
            content += f"""### {policy_id}

| Metric | Value |
|--------|-------|
| Total Evaluations | {m['total_evaluations']} |
| Error Scenarios | {m['error_count']} |
| Macro F1 | {m['macro_f1']:.4f} |
| F1 (PASS) | {m['f1_pass']:.4f} |
| Precision (PASS) | {m['precision_pass']:.4f} |
| Recall (PASS) | {m['recall_pass']:.4f} |

**Gold Distribution:**
- PASS: {m['gold_distribution']['PASS']}
- FAIL: {m['gold_distribution']['FAIL']}
- UNKNOWN: {m['gold_distribution']['UNKNOWN']}
- REVIEW_REQUIRED: {m['gold_distribution']['REVIEW_REQUIRED']}
- NOT_APPLICABLE: {m['gold_distribution']['NOT_APPLICABLE']}

**Predicted Distribution:**
- PASS: {m['predicted_distribution']['PASS']}
- FAIL: {m['predicted_distribution']['FAIL']}
- UNKNOWN: {m['predicted_distribution']['UNKNOWN']}
- REVIEW_REQUIRED: {m['predicted_distribution']['REVIEW_REQUIRED']}
- NOT_APPLICABLE: {m['predicted_distribution']['NOT_APPLICABLE']}

**Per-Class F1:**
- PASS: {m['per_class_f1'].get('PASS', 0):.4f}
- FAIL: {m['per_class_f1'].get('FAIL', 0):.4f}
- UNKNOWN: {m['per_class_f1'].get('UNKNOWN', 0):.4f}
- REVIEW_REQUIRED: {m['per_class_f1'].get('REVIEW_REQUIRED', 0):.4f}

**Error Scenarios:** {', '.join(m['error_scenarios'])}

"""
        
        return content


def main():
    """Execute error inventory."""
    inv = ErrorInventory(repo_root="/Users/kaloha/Desktop/Hybrid Neuro-Symbolic Multi-Agent framework for Auditable Autonomous Governance")
    inv.build_inventory()
    inv.save_results()
    print("\n✅ Phase 8E-A complete")


if __name__ == "__main__":
    main()
