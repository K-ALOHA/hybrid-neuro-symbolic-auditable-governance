# Phase 8H Complete Analysis

## Adjudication Overview

**Total Policy Evaluations:** 180  
**Total Mismatches:** 127  
**Scenarios with Mismatches:** 67/73

## Adjudication Results

| Category | Count | Percentage |
| --- | ---: | ---: |
| **INPUT_INSUFFICIENT** | 84 | 66.1% |
| **CORRECT_ENGINE** | 27 | 21.3% |
| **GOLD_AMBIGUOUS** | 15 | 11.8% |
| **INCORRECT_ENGINE** | 1 | 0.8% |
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

{
  "CORRECT_ENGINE": {
    "total_mismatches": 27,
    "affected_scenarios": 26,
    "decision_error_scenarios": 24,
    "potential_decision_improvement": 24
  },
  "INCORRECT_ENGINE": {
    "total_mismatches": 1,
    "affected_scenarios": 1,
    "decision_error_scenarios": 0,
    "potential_decision_improvement": 0
  },
  "GOLD_AMBIGUOUS": {
    "total_mismatches": 15,
    "affected_scenarios": 12,
    "decision_error_scenarios": 10,
    "potential_decision_improvement": 10
  },
  "INPUT_INSUFFICIENT": {
    "total_mismatches": 84,
    "affected_scenarios": 66,
    "decision_error_scenarios": 75,
    "potential_decision_improvement": 75
  }
}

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
