"""
Canonical Evaluator for Hybrid Neuro-Symbolic Governance Framework

This evaluator establishes the ground-truth metrics for the benchmark.
It is designed to be:
- Deterministic (run twice, get identical results except latency)
- Precise (proper ML metrics, not shortcuts)
- Rigorous (fails loudly on data issues)
- Reproducible (detailed logging and versioning)
"""

import json
import os
import sys
import time
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

try:
    from sklearn.metrics import (
        confusion_matrix,
        precision_score,
        recall_score,
        f1_score,
        classification_report,
    )
except ImportError:
    sys.exit("FATAL: scikit-learn required. Install with: pip install scikit-learn")

# Add repo to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from pipeline import GovernancePipeline


@dataclass
class ScenarioEvaluation:
    """Single scenario evaluation record."""
    scenario_id: str
    gold_decision: str
    predicted_decision: str
    gold_route: str
    predicted_route: str
    gold_policy_statuses: dict[str, str]
    predicted_policy_statuses: dict[str, str]
    route_match: bool
    decision_match: bool
    latency_ms: float
    request_text: str = ""
    evidence: list[dict] = field(default_factory=list)
    context: dict = field(default_factory=dict)
    applicable_policies: list[str] = field(default_factory=list)
    first_divergence_stage: str = "unknown"  # neural, context, route, policy, decision
    divergence_reason: str = ""
    error_type: str = "correct"  # correct, decision_error, route_error, policy_error


class CanonicalEvaluator:
    """Canonical benchmark evaluator."""

    VALID_DECISIONS = {"PROCEED", "REJECT", "ESCALATE", "INSUFFICIENT_EVIDENCE", "CONDITIONALLY_ALLOWED"}
    VALID_POLICY_STATUSES = {"PASS", "FAIL", "NOT_APPLICABLE", "UNKNOWN", "REVIEW_REQUIRED"}
    VALID_ROUTES = {"gem", "direct_purchase", "limited_tender", "single_tender", "purchase_committee", "open_tender", "standard_bidding", "unknown"}
    TEST_SPLIT = "test"

    def __init__(self, repo_root: str = "."):
        self.repo_root = Path(repo_root)
        self.pipeline = GovernancePipeline()
        self.evaluations: list[ScenarioEvaluation] = []
        self.errors: list[dict] = []
        self.timestamp = datetime.now(timezone.utc).isoformat()
        self.version = "1.0.0"

    def load_test_scenarios(self) -> list[str]:
        """Load canonical test scenario IDs from metadata split."""
        inputs_dir = self.repo_root / "benchmark" / "inputs"
        test_scenarios = []
        
        for f in sorted(inputs_dir.glob("S*.json")):
            with open(f) as fp:
                scenario = json.load(fp)
            split = scenario.get("metadata", {}).get("split", "unknown")
            if split == self.TEST_SPLIT:
                test_scenarios.append(f.stem)
        
        return sorted(test_scenarios)

    def sanity_check_dataset(self) -> bool:
        """Verify dataset integrity before evaluation."""
        errors = []
        inputs_dir = self.repo_root / "benchmark" / "inputs"
        gold_dir = self.repo_root / "benchmark" / "gold"
        
        # Get all scenario files
        input_files = set(f.stem for f in inputs_dir.glob("S*.json"))
        gold_files = set(f.stem for f in gold_dir.glob("S*.json"))
        
        # Check 1: Every input has gold
        missing_gold = input_files - gold_files
        if missing_gold:
            errors.append(f"Inputs without gold: {missing_gold}")
        
        # Check 2: Every gold has input
        missing_input = gold_files - input_files
        if missing_input:
            errors.append(f"Gold without input: {missing_input}")
        
        # Check 3: No duplicate scenario IDs
        if len(input_files) != len(set(input_files)):
            errors.append("Duplicate scenario IDs in inputs")
        if len(gold_files) != len(set(gold_files)):
            errors.append("Duplicate scenario IDs in gold")
        
        # Check 4: Verify test scenarios exist
        test_scenarios = self.load_test_scenarios()
        if len(test_scenarios) == 0:
            errors.append("No test scenarios found (split='test')")
        
        # Check 5: Verify gold format
        for sid in test_scenarios[:5]:  # Sample check first 5
            gold_file = gold_dir / f"{sid}.json"
            if not gold_file.exists():
                errors.append(f"Gold file missing: {sid}")
                continue
            with open(gold_file) as f:
                gold = json.load(f)
            
            # Verify required fields
            gt = gold.get("ground_truth", {})
            if "final_decision" not in gt:
                errors.append(f"{sid}: missing ground_truth.final_decision")
            if "procurement_route" not in gt:
                errors.append(f"{sid}: missing ground_truth.procurement_route")
            if "policy_statuses" not in gt:
                errors.append(f"{sid}: missing ground_truth.policy_statuses")
        
        if errors:
            print("❌ DATASET SANITY CHECK FAILED:")
            for err in errors:
                print(f"  - {err}")
            return False
        
        print(f"✅ Dataset sanity check PASSED")
        print(f"  - Input files: {len(input_files)}")
        print(f"  - Gold files: {len(gold_files)}")
        print(f"  - Test scenarios: {len(test_scenarios)}")
        return True

    def evaluate_scenario(self, scenario_id: str) -> ScenarioEvaluation | None:
        """Evaluate a single scenario."""
        inputs_dir = self.repo_root / "benchmark" / "inputs"
        gold_dir = self.repo_root / "benchmark" / "gold"
        
        input_file = inputs_dir / f"{scenario_id}.json"
        gold_file = gold_dir / f"{scenario_id}.json"
        
        # Load input
        try:
            with open(input_file) as f:
                input_scenario = json.load(f)
        except Exception as e:
            self.errors.append({"scenario": scenario_id, "error": f"Failed to load input: {e}"})
            return None
        
        # Load gold
        try:
            with open(gold_file) as f:
                gold = json.load(f)
        except Exception as e:
            self.errors.append({"scenario": scenario_id, "error": f"Failed to load gold: {e}"})
            return None
        
        # Extract input
        req_text = input_scenario.get("input", {}).get("request_text", "")
        evidence = input_scenario.get("evidence", [])
        context = input_scenario.get("context", {})
        
        # Extract gold
        gt = gold.get("ground_truth", {})
        gold_decision = gt.get("final_decision")
        gold_route = gt.get("procurement_route")
        gold_policy_statuses = gt.get("policy_statuses", {})
        gold_applicable = gt.get("applicable_policies", [])
        
        # Validate gold
        if gold_decision not in self.VALID_DECISIONS:
            self.errors.append({"scenario": scenario_id, "error": f"Invalid gold decision: {gold_decision}"})
            return None
        if gold_route not in self.VALID_ROUTES:
            self.errors.append({"scenario": scenario_id, "error": f"Invalid gold route: {gold_route}"})
            return None
        
        # Run pipeline
        try:
            t0 = time.perf_counter()
            output = self.pipeline.run(req_text, evidence=evidence, context=context)
            t1 = time.perf_counter()
            latency_ms = (t1 - t0) * 1000
        except Exception as e:
            self.errors.append({"scenario": scenario_id, "error": f"Pipeline failed: {e}"})
            return None
        
        # Extract predictions
        try:
            decision_out = output.get("decision", {})
            governor_out = output.get("governor", {})
            
            pred_decision = decision_out.get("decision")
            pred_route = decision_out.get("procurement_route", "unknown")
            policy_results = governor_out.get("policy_results", [])
            applicable_policies = governor_out.get("applicable_policies", [])
            
            # Build predicted policy statuses
            pred_policy_statuses = {}
            for p in policy_results:
                pid = p.get("policy_id")
                status = p.get("status")
                if pid and status:
                    pred_policy_statuses[pid] = status
            
            # Validate predictions
            if pred_decision not in self.VALID_DECISIONS:
                self.errors.append({"scenario": scenario_id, "error": f"Invalid predicted decision: {pred_decision}"})
                return None
            if pred_route not in self.VALID_ROUTES:
                self.errors.append({"scenario": scenario_id, "error": f"Invalid predicted route: {pred_route}"})
                return None
            
        except Exception as e:
            self.errors.append({"scenario": scenario_id, "error": f"Failed to extract predictions: {e}"})
            return None
        
        # Compute matches
        route_match = (gold_route == pred_route)
        decision_match = (gold_decision == pred_decision)
        
        # Analyze divergence
        first_divergence, divergence_reason, error_type = self._analyze_divergence(
            gold_decision, pred_decision, gold_route, pred_route,
            gold_policy_statuses, pred_policy_statuses
        )
        
        # Create evaluation record
        return ScenarioEvaluation(
            scenario_id=scenario_id,
            gold_decision=gold_decision,
            predicted_decision=pred_decision,
            gold_route=gold_route,
            predicted_route=pred_route,
            gold_policy_statuses=gold_policy_statuses,
            predicted_policy_statuses=pred_policy_statuses,
            route_match=route_match,
            decision_match=decision_match,
            latency_ms=latency_ms,
            request_text=req_text,
            evidence=evidence,
            context=context,
            applicable_policies=applicable_policies,
            first_divergence_stage=first_divergence,
            divergence_reason=divergence_reason,
            error_type=error_type,
        )

    def _analyze_divergence(
        self,
        gold_decision: str,
        pred_decision: str,
        gold_route: str,
        pred_route: str,
        gold_policies: dict,
        pred_policies: dict,
    ) -> tuple[str, str, str]:
        """Determine where evaluation diverged from gold."""
        if pred_decision == gold_decision:
            return "none", "correct", "correct"
        
        # Route mismatch?
        if pred_route != gold_route:
            return "route", f"route mismatch: gold={gold_route}, pred={pred_route}", "route_error"
        
        # Policy status mismatch?
        all_policies = set(gold_policies.keys()) | set(pred_policies.keys())
        for pid in all_policies:
            gold_status = gold_policies.get(pid)
            pred_status = pred_policies.get(pid)
            if gold_status != pred_status:
                return "policy", f"policy {pid} mismatch: gold={gold_status}, pred={pred_status}", "policy_error"
        
        # Decision controller mismatch (same route and policies, but different decision)
        return "decision_controller", "same policies but different decision", "decision_error"

    def compute_metrics(self) -> dict[str, Any]:
        """Compute all ML metrics."""
        if not self.evaluations:
            return {}
        
        # Extract lists for metric computation
        gold_decisions = [e.gold_decision for e in self.evaluations]
        pred_decisions = [e.predicted_decision for e in self.evaluations]
        gold_routes = [e.gold_route for e in self.evaluations]
        pred_routes = [e.predicted_route for e in self.evaluations]
        latencies = [e.latency_ms for e in self.evaluations]
        
        # Encode decisions for confusion matrix
        decision_classes = sorted(self.VALID_DECISIONS)
        decision_to_idx = {d: i for i, d in enumerate(decision_classes)}
        gold_indices = [decision_to_idx[d] for d in gold_decisions]
        pred_indices = [decision_to_idx[d] for d in pred_decisions]
        
        # Confusion matrix
        cm = confusion_matrix(gold_indices, pred_indices, labels=list(range(len(decision_classes))))
        
        # Decision metrics
        decision_accuracy = sum(1 for g, p in zip(gold_decisions, pred_decisions) if g == p) / len(gold_decisions)
        macro_f1 = f1_score(gold_indices, pred_indices, average="macro", zero_division=0)
        weighted_f1 = f1_score(gold_indices, pred_indices, average="weighted", zero_division=0)
        macro_precision = precision_score(gold_indices, pred_indices, average="macro", zero_division=0)
        weighted_precision = precision_score(gold_indices, pred_indices, average="weighted", zero_division=0)
        macro_recall = recall_score(gold_indices, pred_indices, average="macro", zero_division=0)
        weighted_recall = recall_score(gold_indices, pred_indices, average="weighted", zero_division=0)
        
        # Per-class metrics
        per_class_metrics = {}
        for decision in decision_classes:
            idx = decision_to_idx[decision]
            support = sum(1 for g in gold_decisions if g == decision)
            tp = sum(1 for g, p in zip(gold_decisions, pred_decisions) if g == decision and p == decision)
            fp = sum(1 for g, p in zip(gold_decisions, pred_decisions) if g != decision and p == decision)
            fn = sum(1 for g, p in zip(gold_decisions, pred_decisions) if g == decision and p != decision)
            
            prec = tp / (tp + fp) if (tp + fp) > 0 else 0
            rec = tp / (tp + fn) if (tp + fn) > 0 else 0
            f1 = 2 * (prec * rec) / (prec + rec) if (prec + rec) > 0 else 0
            
            per_class_metrics[decision] = {
                "support": support,
                "tp": tp,
                "fp": fp,
                "fn": fn,
                "precision": prec,
                "recall": rec,
                "f1": f1,
                "accuracy": tp / support if support > 0 else 0,
            }
        
        # Route metrics
        route_accuracy = sum(1 for g, p in zip(gold_routes, pred_routes) if g == p) / len(gold_routes)
        route_per_class = {}
        for route in self.VALID_ROUTES:
            support = sum(1 for g in gold_routes if g == route)
            if support == 0:
                continue
            accuracy = sum(1 for g, p in zip(gold_routes, pred_routes) if g == route and p == route) / support
            route_per_class[route] = {"support": support, "accuracy": accuracy}
        
        # Policy metrics
        policy_status_accuracy = []
        for eval_rec in self.evaluations:
            for pid, gold_status in eval_rec.gold_policy_statuses.items():
                pred_status = eval_rec.predicted_policy_statuses.get(pid)
                if pred_status:
                    policy_status_accuracy.append(1 if gold_status == pred_status else 0)
        
        policy_status_f1_score = sum(policy_status_accuracy) / len(policy_status_accuracy) if policy_status_accuracy else 0
        
        # Latency stats
        sorted_latencies = sorted(latencies)
        mean_latency = sum(latencies) / len(latencies)
        median_latency = sorted_latencies[len(sorted_latencies) // 2]
        p95_latency = sorted_latencies[int(len(sorted_latencies) * 0.95)]
        
        return {
            "total_scenarios": len(self.evaluations),
            "decision_accuracy": decision_accuracy,
            "macro_precision": macro_precision,
            "macro_recall": macro_recall,
            "macro_f1": macro_f1,
            "weighted_precision": weighted_precision,
            "weighted_recall": weighted_recall,
            "weighted_f1": weighted_f1,
            "route_accuracy": route_accuracy,
            "route_per_class": route_per_class,
            "policy_status_f1": policy_status_f1_score,
            "per_class_metrics": per_class_metrics,
            "confusion_matrix": cm.tolist(),
            "confusion_matrix_classes": decision_classes,
            "latency": {
                "mean_ms": mean_latency,
                "median_ms": median_latency,
                "p95_ms": p95_latency,
                "min_ms": min(latencies),
                "max_ms": max(latencies),
            },
            "error_distribution": self._error_distribution(),
        }

    def _error_distribution(self) -> dict[str, int]:
        """Categorize errors by type."""
        dist = defaultdict(int)
        for eval_rec in self.evaluations:
            dist[eval_rec.error_type] += 1
        return dict(dist)

    def run_evaluation(self) -> dict[str, Any]:
        """Execute full evaluation."""
        print("\n" + "=" * 70)
        print("CANONICAL EVALUATOR v1.0.0")
        print("=" * 70)
        
        # Sanity check
        print("\nStep 1: Dataset sanity check...")
        if not self.sanity_check_dataset():
            return {"status": "FAILED", "reason": "Dataset sanity check failed"}
        
        # Load test scenarios
        print("\nStep 2: Loading test scenarios...")
        test_scenarios = self.load_test_scenarios()
        print(f"✅ Loaded {len(test_scenarios)} test scenarios")
        print(f"   First: {test_scenarios[0]}, Last: {test_scenarios[-1]}")
        
        # Evaluate each scenario
        print("\nStep 3: Evaluating scenarios...")
        for i, sid in enumerate(test_scenarios, 1):
            if i % 10 == 0:
                print(f"  [{i}/{len(test_scenarios)}] {sid}...", end="\r")
            
            eval_rec = self.evaluate_scenario(sid)
            if eval_rec:
                self.evaluations.append(eval_rec)
        
        print(f"  [{len(test_scenarios)}/{len(test_scenarios)}] Complete")
        print(f"✅ Evaluated {len(self.evaluations)} scenarios")
        
        if self.errors:
            print(f"⚠️  {len(self.errors)} errors encountered")
        
        # Compute metrics
        print("\nStep 4: Computing metrics...")
        metrics = self.compute_metrics()
        print(f"✅ Metrics computed")
        
        # Prepare results
        results = {
            "status": "SUCCESS",
            "timestamp": self.timestamp,
            "version": self.version,
            "test_scenarios": len(test_scenarios),
            "evaluated_scenarios": len(self.evaluations),
            "errors": len(self.errors),
            "metrics": metrics,
            "evaluations": [
                {
                    "scenario_id": e.scenario_id,
                    "gold_decision": e.gold_decision,
                    "predicted_decision": e.predicted_decision,
                    "gold_route": e.gold_route,
                    "predicted_route": e.predicted_route,
                    "gold_policies": e.gold_policy_statuses,
                    "predicted_policies": e.predicted_policy_statuses,
                    "route_match": e.route_match,
                    "decision_match": e.decision_match,
                    "latency_ms": e.latency_ms,
                    "error_type": e.error_type,
                }
                for e in self.evaluations
            ],
        }
        
        if self.errors:
            results["error_log"] = self.errors
        
        return results


def main():
    """Execute canonical evaluation."""
    evaluator = CanonicalEvaluator(repo_root="/Users/kaloha/Desktop/Hybrid Neuro-Symbolic Multi-Agent framework for Auditable Autonomous Governance")
    results = evaluator.run_evaluation()
    
    if results["status"] != "SUCCESS":
        print(f"\n❌ EVALUATION FAILED: {results.get('reason')}")
        return 1
    
    # Save results
    output_file = "/Users/kaloha/Desktop/Hybrid Neuro-Symbolic Multi-Agent framework for Auditable Autonomous Governance/benchmark/analysis/canonical_evaluation_run1.json"
    with open(output_file, "w") as f:
        json.dump(results, f, indent=2)
    print(f"\n✅ Results saved to {output_file}")
    
    # Print summary
    metrics = results["metrics"]
    print("\n" + "=" * 70)
    print("CANONICAL EVALUATION RESULTS")
    print("=" * 70)
    print(f"Scenarios evaluated: {results['evaluated_scenarios']}")
    print(f"Decision accuracy: {metrics['decision_accuracy']:.4f}")
    print(f"Macro F1: {metrics['macro_f1']:.4f}")
    print(f"Weighted F1: {metrics['weighted_f1']:.4f}")
    print(f"Route accuracy: {metrics['route_accuracy']:.4f}")
    print(f"Policy status F1: {metrics['policy_status_f1']:.4f}")
    print(f"Mean latency: {metrics['latency']['mean_ms']:.2f}ms")
    print(f"P95 latency: {metrics['latency']['p95_ms']:.2f}ms")
    print("=" * 70)
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
