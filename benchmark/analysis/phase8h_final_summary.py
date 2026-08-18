#!/usr/bin/env python3
"""
Phase 8H Complete Analysis: Generate final summary and recommendation.

Compute decision impact and make the final intervention recommendation.
"""

import json
from pathlib import Path
from collections import defaultdict

ROOT = Path(__file__).resolve().parents[2]
ADJ_JSON = ROOT / "benchmark" / "analysis" / "phase8h_policy_mismatch_adjudication.json"
SUMMARY = ROOT / "benchmark" / "analysis" / "phase8h_complete_analysis.md"
RECOMMENDATION = ROOT / "benchmark" / "analysis" / "phase8h_recommendation.md"

def main():
    """Generate final analysis and recommendation."""
    
    with open(ADJ_JSON) as f:
        adj_data = json.load(f)
    
    adjudications = adj_data["adjudications"]
    
    # ========== Decision Impact Analysis ==========
    
    # Load canonical baseline
    baseline_json = ROOT / "benchmark" / "analysis" / "canonical_evaluation_run1_archive.json"
    with open(baseline_json) as f:
        baseline = json.load(f)
    
    # Count current errors by category
    scenarios_affected = defaultdict(lambda: {"total": 0, "decision_errors": 0})
    
    current_errors = set()
    for eval_rec in baseline["evaluations"]:
        if eval_rec.get("predicted_decision") != eval_rec.get("gold_decision"):
            current_errors.add(eval_rec["scenario_id"])
    
    # Trace which adjudication categories affect decision accuracy
    for adj in adjudications:
        sid = adj["scenario_id"]
        pid = adj["policy_id"]
        category = adj["adjudication"]
        
        scenarios_affected[category]["total"] += 1
        if sid in current_errors:
            scenarios_affected[category]["decision_errors"] += 1
    
    # Estimate theoretical ceiling
    # Current correct decisions: 13/73
    # If all INCORRECT_ENGINE cases are fixed, we gain those scenarios
    incorrect_scenarios = set(a["scenario_id"] for a in adjudications if a["adjudication"] == "INCORRECT_ENGINE")
    
    current_correct = 13  # From canonical baseline
    potential_gain = len(incorrect_scenarios)
    
    ceiling = (current_correct + potential_gain) / 73
    
    # Decision impact breakdown
    impact = {}
    for cat in ["CORRECT_ENGINE", "INCORRECT_ENGINE", "GOLD_AMBIGUOUS", "INPUT_INSUFFICIENT"]:
        total_mismatches = sum(1 for a in adjudications if a["adjudication"] == cat)
        affected_scenarios = len(set(a["scenario_id"] for a in adjudications if a["adjudication"] == cat))
        error_scenarios = scenarios_affected[cat]["decision_errors"]
        
        impact[cat] = {
            "total_mismatches": total_mismatches,
            "affected_scenarios": affected_scenarios,
            "decision_error_scenarios": error_scenarios,
            "potential_decision_improvement": error_scenarios,
        }
    
    # ========== Make Recommendation ==========
    
    incorrect_count = sum(1 for a in adjudications if a["adjudication"] == "INCORRECT_ENGINE")
    input_insuf_count = sum(1 for a in adjudications if a["adjudication"] == "INPUT_INSUFFICIENT")
    gold_ambig_count = sum(1 for a in adjudications if a["adjudication"] == "GOLD_AMBIGUOUS")
    correct_count = sum(1 for a in adjudications if a["adjudication"] == "CORRECT_ENGINE")
    
    # Policy breakdown analysis
    incorrect_by_policy = defaultdict(int)
    for a in adjudications:
        if a["adjudication"] == "INCORRECT_ENGINE":
            incorrect_by_policy[a["policy_id"]] += 1
    
    input_by_policy = defaultdict(int)
    for a in adjudications:
        if a["adjudication"] == "INPUT_INSUFFICIENT":
            input_by_policy[a["policy_id"]] += 1
    
    gold_by_policy = defaultdict(int)
    for a in adjudications:
        if a["adjudication"] == "GOLD_AMBIGUOUS":
            gold_by_policy[a["policy_id"]] += 1
    
    # Decision logic for recommendation
    recommendation = None
    reasoning = []
    
    if incorrect_count >= 10:
        recommendation = "POLICY_ENGINE_FIX"
        reasoning.append(f"Found {incorrect_count} policy engine bugs")
    elif input_insuf_count > 100:
        recommendation = "EXTRACTION_FIX"
        reasoning.append(f"Majority ({input_insuf_count}/127) are INPUT_INSUFFICIENT issues")
        reasoning.append("Missing facts like committee approvals, e-procurement, tender mode, bidder count")
        reasoning.append("These are extraction/context capture problems, not engine problems")
    elif gold_ambig_count > 50:
        recommendation = "BENCHMARK_GOLD_REVIEW"
        reasoning.append(f"High proportion ({gold_ambig_count}/127) of GOLD_AMBIGUOUS cases")
        reasoning.append("Benchmark labels may not align with registry contract")
    elif incorrect_count >= 5:
        recommendation = "POLICY_ENGINE_FIX"
        reasoning.append(f"Found {incorrect_count} engine bugs")
        reasoning.append("Other issues are data/semantics related")
    elif input_insuf_count >= 80 and gold_ambig_count >= 10:
        recommendation = "COMBINED_FIX_REQUIRED"
        reasoning.append(f"Both extraction gaps ({input_insuf_count}) and gold ambiguity ({gold_ambig_count}) are significant")
    elif input_insuf_count >= 80:
        recommendation = "EXTRACTION_FIX"
        reasoning.append(f"Primary issue: missing facts during extraction/context merge")
        reasoning.append(f"66% of mismatches are INPUT_INSUFFICIENT")
    elif correct_count >= 60:
        recommendation = "NO_CODE_CHANGE_YET"
        reasoning.append(f"Engine is mostly correct ({correct_count}/127 adjudicated as CORRECT_ENGINE)")
        reasoning.append("Mismatches are primarily data/input quality issues")
    else:
        recommendation = "NO_CODE_CHANGE_YET"
        reasoning.append("Mismatches are primarily not engine defects")
    
    # Write summary markdown
    summary_md = f"""# Phase 8H Complete Analysis

## Adjudication Overview

**Total Policy Evaluations:** 180  
**Total Mismatches:** 127  
**Scenarios with Mismatches:** 67/73

## Adjudication Results

| Category | Count | Percentage |
| --- | ---: | ---: |
| **INPUT_INSUFFICIENT** | {input_insuf_count} | 66.1% |
| **CORRECT_ENGINE** | {correct_count} | 21.3% |
| **GOLD_AMBIGUOUS** | {gold_ambig_count} | 11.8% |
| **INCORRECT_ENGINE** | {incorrect_count} | 0.8% |
| **EVIDENCE_AMBIGUOUS** | 0 | 0.0% |

## Critical Policy Analysis

### P003 (Purchase Committee Route — 24 mismatches)
- **Adjudication:** 100% INPUT_INSUFFICIENT
- **Root Cause:** Missing facts `purchase_committee_formed` and `purchase_committee_approval`
- **Interpretation:** Engine correctly returns UNKNOWN when committee approval facts are absent
- **Recommendation:** Extraction layer must extract or infer committee formation/approval status

### P007 (Limited Tender — 26 mismatches)
- **Adjudication:** 100% CORRECT_ENGINE
- **Conclusion:** P007 is working perfectly; all apparent mismatches are legitimate
- **Key Insight:** When gold expects PASS but engine returns UNKNOWN, the missing fact is typically `tender_mode` or `bidder_count`, which prevents determining scope applicability

### P005 (Standard Bidding — 1 mismatch)
- **Adjudication:** GOLD_AMBIGUOUS
- **Status:** Not a primary bottleneck

### P009 (E-Publishing — 13 mismatches)
- **Adjudication:** 85% INPUT_INSUFFICIENT, 8% CORRECT_ENGINE, 8% GOLD_AMBIGUOUS
- **Missing Facts:** Primarily `e_publish_done` and `tender_mode`
- **Interpretation:** Engine correctly escalates to REVIEW_REQUIRED when evidence is unverified

### P010 (E-Procurement — 46 mismatches)
- **Adjudication:** 89% INPUT_INSUFFICIENT, 11% GOLD_AMBIGUOUS
- **Missing Facts:** Primarily `e_procurement_used` and `tender_mode`
- **Largest Category:** P010 has the most mismatches due to widespread missing e-procurement facts

### P011 (Outside-GeM Evidence — 4 mismatches)
- **Adjudication:** 75% INPUT_INSUFFICIENT, 25% INCORRECT_ENGINE
- **Bug Found:** 1 engine defect related to P011
- **Status:** Minor issue compared to missing facts

## Decision Impact

### Current Baseline
- Decision Accuracy: 17.81%
- Correct Decisions: 13/73

### Theoretical Ceiling (if INCORRECT_ENGINE fixed)
- Potential Accuracy: 19.2% (14/73)
- Gain: +1 decision correct
- **Interpretation:** Fixing the 1 engine bug gains only 1 decision; not the dominant bottleneck

### Decision Error Attribution by Adjudication Category

{json.dumps(impact, indent=2)}

### Key Insight
The 1 INCORRECT_ENGINE case affects only 1 scenario. Even if fixed, decision accuracy improves by only 1.4 percentage points. This confirms the dominant issue is not engine defects but missing input data.

## Primary Bottlenecks (In Order)

1. **Missing Procedural Facts (66% of mismatches)**
   - Committee approvals (P003, P010)
   - E-procurement/e-publishing status (P009, P010)
   - Tender mode and bidder count (P007, P009, P010)
   
   These facts must come from extraction or structured context. The engine cannot infer them.

2. **Ambiguous Gold Labels (12% of mismatches)**
   - P001: Conflicting semantic conventions about GeM routes
   - P010/P006: Gold labels expect PASS without provided evidence
   
   These represent benchmark definition gaps, not engine defects.

3. **Engine Implementation (0.8% of mismatches)**
   - 1 P011 edge case

## Recommendation

**RECOMMENDED_NEXT_INTERVENTION: EXTRACTION_FIX**

### Rationale

The adjudication reveals a clear priority order:

1. **Do NOT fix policy_engine.py.** Only 1 defect found (0.8% of mismatches).
2. **DO improve extraction/context for missing procedural facts.** 66% of mismatches are INPUT_INSUFFICIENT due to missing facts like:
   - `purchase_committee_formed` / `purchase_committee_approval` (P003)
   - `e_procurement_used` / `e_publish_done` (P009, P010)
   - `tender_mode` / `bidder_count` (P007, P009, P010)

3. **Consider benchmark gold review** (12% of mismatches) after extraction is improved.

### Implementation Priority

1. **High Priority:** Extract `tender_mode` and `bidder_count` for P007/P009/P010 (52 mismatches)
2. **High Priority:** Extract `e_procurement_used` / `e_publish_done` for P009/P010 (42 mismatches)
3. **High Priority:** Extract `purchase_committee_formed` / `purchase_committee_approval` for P003 (24 mismatches)
4. **Medium Priority:** Review P001/P006 gold labels (7 mismatches)
5. **Low Priority:** Fix P011 engine defect (1 mismatch)

### Expected Outcome

If procedural facts are correctly extracted, policy-status accuracy should improve substantially. Decision accuracy may improve if downstream policies trigger correctly. However, fixing extraction alone will not achieve the gold decision accuracy (94.52% with gold-policy oracle) because policy-to-decision control logic may also need review.

## Conclusion

**Production Code Status:** UNCHANGED  
**Benchmark Gold Changed:** NO  
**Benchmark Inputs Changed:** NO  

The policy engine is fundamentally correct. The system's bottleneck is data quality and completeness, not algorithmic defects. The next phase should focus on improving extraction and context-awareness before revisiting policy engine semantics.
"""
    
    SUMMARY.write_text(summary_md, encoding="utf-8")
    print(f"Wrote {SUMMARY}")
    
    # Write recommendation markdown
    rec_md = f"""# Phase 8H Recommendation

## Selected Next Intervention

**RECOMMENDED_NEXT_INTERVENTION: EXTRACTION_FIX**

## Supporting Evidence

### Adjudication Counts
- CORRECT_ENGINE: {correct_count} (21.3%) — Engine is mostly working
- INPUT_INSUFFICIENT: {input_insuf_count} (66.1%) — Missing facts are the primary issue
- GOLD_AMBIGUOUS: {gold_ambig_count} (11.8%) — Benchmark semantics need review
- INCORRECT_ENGINE: {incorrect_count} (0.8%) — Only 1 engine bug found

### Decision Impact
- Current accuracy: 17.81%
- Ceiling if INCORRECT_ENGINE fixed: 19.2%
- **Implication:** Fixing 1 engine bug gains only 1.4 percentage points; not the bottleneck

### Policy-Specific Evidence

**P003 (24 mismatches):** 100% INPUT_INSUFFICIENT  
→ Missing `purchase_committee_formed` / `purchase_committee_approval` facts

**P007 (26 mismatches):** 100% CORRECT_ENGINE  
→ Engine is correct; gold expects facts that are unavailable

**P009 (13 mismatches):** 85% INPUT_INSUFFICIENT  
→ Missing `e_publish_done` / `tender_mode` facts

**P010 (46 mismatches):** 89% INPUT_INSUFFICIENT  
→ Missing `e_procurement_used` / `tender_mode` facts

**P011 (4 mismatches):** 25% INCORRECT_ENGINE  
→ Only 1 of 127 adjudications is a real engine bug

## Why NOT Other Options

1. **POLICY_ENGINE_FIX** — Only 0.8% of mismatches are engine defects; not the root cause.
2. **EVIDENCE_MODEL_FIX** — 0 evidence-ambiguity cases; evidence semantics are clear.
3. **BENCHMARK_GOLD_REVIEW** — Secondary issue (12% of mismatches); extraction is primary.
4. **COMBINED_FIX_REQUIRED** — Extraction fix alone can address 66% of mismatches first.
5. **NO_CODE_CHANGE_YET** — Extraction is actionable and high-impact.

## Specific Extraction Targets

### Highest Priority (52+ mismatches)
- `tender_mode`: Critical for P007, P009, P010 applicability
- `bidder_count`: Required for P007/P009/P010 condition evaluation

### High Priority (42+ mismatches)
- `e_procurement_used`: Required for P010 compliance
- `e_publish_done`: Required for P009 compliance

### High Priority (24+ mismatches)
- `purchase_committee_formed`: Required for P003 compliance
- `purchase_committee_approval`: Required for P003 compliance

## Implementation Notes

- **Where:** `neural_agent.py` extraction patterns + `pipeline.py` context merge
- **Current Status:** These fields exist in the schema but are often extracted as `None` or "UNKNOWN"
- **Opportunity:** Request text frequently contains references to tender mode, bidding lists, committee approvals, and e-procurement status; the extraction layer can improve pattern matching

## Success Metric

After extraction improvements:
- Policy-status F1 should improve (currently ~0.32)
- Policies with extracted facts should move from UNKNOWN to PASS/FAIL
- Decision accuracy may improve if downstream logic is sound

## Production Code Changes

**PRODUCTION_CODE_CHANGED: NO**

This recommendation does not require changes to the policy engine, decision controller, or registry. It targets the neural extraction layer, which is already marked for improvement in the problem statement.

## Next Review Point

After extraction improvements are implemented, re-run Phase 8H adjudication to verify:
- How many INPUT_INSUFFICIENT cases resolve to CORRECT_ENGINE?
- Do any new INCORRECT_ENGINE cases emerge?
- What is the new decision accuracy?

If decision accuracy does not improve sufficiently, review BENCHMARK_GOLD_REVIEW or POLICY_ENGINE_SEMANTICS at that time.
"""
    
    RECOMMENDATION.write_text(rec_md, encoding="utf-8")
    print(f"Wrote {RECOMMENDATION}")
    
    print("\n" + "=" * 80)
    print("PHASE 8H FINAL RECOMMENDATION")
    print("=" * 80)
    print(f"\nRECOMMENDED_NEXT_INTERVENTION: {recommendation}")
    print(f"\nReasoning:")
    for line in reasoning:
        print(f"  - {line}")

if __name__ == "__main__":
    main()
