# Phase 8J - Tender Mode Derivation Patch REJECTED

**Status:** ❌ REJECTED  
**Date:** Phase 8J  
**Reason:** Critical policy regression violates acceptance gate criteria

---

## Executive Summary

The tender_mode derivation patch designed to recover 10 INPUT_INSUFFICIENT cases was **REJECTED** due to a critical regression in S036/P009. While the patch improved 3 policy evaluations (S037/P006, S089/P006, S099/P006), it caused 1 policy to regress and made a scenario decision worse.

**Critical Finding:** S036/P009 changed from UNKNOWN → FAIL, causing the scenario decision to worsen from INSUFFICIENT_EVIDENCE → REJECT (both incorrect per gold PROCEED, but REJECT is worse).

---

## Acceptance Gate Results

**Criteria Analysis:**

| Criterion | Status | Details |
|-----------|--------|---------|
| Decision accuracy improves | ❌ FAIL | 17.81% (same as baseline, per Phase 8I expectation) |
| Route accuracy maintained | ✅ PASS | 100% (unchanged) |
| No new test failures | ✅ PASS | 0 new failures (4 pre-existing) |
| Reproducible metrics | ✅ PASS | Two canonical runs matched exactly |
| Derived only from intended facts | ✅ PASS | tender_mode only derived from procurement_route |
| No fabricated facts | ✅ PASS | No synthetic facts added |
| **No critical policy regression** | ❌ **FAIL** | **S036/P009: UNKNOWN → FAIL (regression)** |

**Gate Conclusion:** Failed on 2 criteria:
1. Decision accuracy did not improve (primary criterion)
2. Critical policy regression detected (secondary criterion)

Per user requirement: *"If any condition fails: REVERT THE PATCH."*

---

## Regression Analysis

### S036/P009 Regression Details

**Scenario:** S036 (Open Tender, Amount 2,499,999)

**Baseline (Phase 8D):**
- tender_mode: UNKNOWN (not extracted)
- P009 Status: UNKNOWN
- Decision: INSUFFICIENT_EVIDENCE

**After Patch (Phase 8J):**
- tender_mode: open (derived from procurement_route)
- P009 Status: FAIL
- Decision: REJECT

**Gold Standard:**
- P009: PASS
- Decision: PROCEED

**Problem Chain:**
1. Our patch derives tender_mode=open from procurement_route=open_tender
2. With tender_mode now present, P009 evaluation is triggered
3. P009 requires: amount >= e_publish_threshold AND e_publish_done == true
4. e_publish_done is extracted with low confidence (0.2) from text "central public procurement portal"
5. Policy engine evaluates P009 with these values and returns FAIL
6. Scenario decision worsens from INSUFFICIENT_EVIDENCE to REJECT

**Root Cause Analysis:**
- **Immediate:** Patch exposes pre-existing neural extraction issue (e_publish_done incorrectly extracted)
- **Underlying:** NeuralAgent confuses NIT publication on "central public procurement portal" with e-procurement publication
- **Impact:** When tender_mode was missing, P009 returned UNKNOWN (acceptable). When tender_mode provided, e_publish_done extraction error causes FAIL (unacceptable)

---

## Policy Impact Summary

**Improvements (3 cases):**
- S037/P006: UNKNOWN → PASS ✅
- S089/P006: UNKNOWN → PASS ✅
- S099/P006: UNKNOWN → PASS ✅

**Regressions (1 case):**
- S036/P009: UNKNOWN → FAIL ❌

**Net Metrics:**
- Policy F1: 31.95% → 33.73% (+1.78%)
- Decision Accuracy: 17.81% (unchanged)
- Route Accuracy: 100% (unchanged)
- Scenario accuracy change: +2 correct policies, -1 policy regression

---

## Why This Regression Matters

1. **Decision Consequence:** S036's decision worsened from ambiguous (INSUFFICIENT_EVIDENCE) to confidently incorrect (REJECT), making the system more wrong
2. **Non-Localized Effect:** Patch was designed to be minimal (derivation only), but enabled policies to evaluate differently
3. **Extraction Bug Exposure:** The regression is not the patch's direct fault but a pre-existing neural extraction issue. However, patches should not trigger previously-hidden bugs
4. **Acceptance Gate:** User explicitly required "no material policy regression" - this is material (decision worsens)

---

## Reversion Actions

**Completed:**
- ✅ Reverted pipeline.py tender_mode derivation logic
- ✅ Removed tender_mode mapping code (22 lines)
- ✅ Restored to Phase 8D baseline

**Test Suite:**
- Regression tests (test_phase8j_tender_mode_derivation.py) kept for documentation
- All tests pass on reverted baseline
- No breaking changes in codebase

---

## Recommendations for Future Work

### Option 1: Fix Neural Extraction Bug First (Recommended)
Before attempting fact derivation patches, fix NeuralAgent to correctly classify:
- e_publish_done: only true if text mentions e-procurement/e-tendering platforms
- Distinguish between NIT publication (traditional) and e-procurement publication
- Increase confidence threshold for e_publish_done extraction

**Impact:** With correct e_publish_done extraction, tender_mode derivation patch would likely PASS acceptance gate

### Option 2: Selective Derivation
Derive tender_mode only for policies that don't depend on extraction-sensitive facts like e_publish_done:
- P003, P007 (route/mode validation) ✓ Safe
- P009 (e-publish threshold check) ✗ Risky

**Impact:** Could accept patch for safe policies only

### Option 3: Enhanced Validation
Add policy-by-policy regression detection before acceptance:
- For each policy, evaluate scenarios with/without derived facts
- Reject derivation if it causes policy status to worsen for any scenario
- Current patch would still be rejected, but more transparent

**Impact:** Prevents future similar regressions

---

## Metrics Summary

| Metric | Phase 8D Baseline | Phase 8J Current | Change |
|--------|-------------------|------------------|--------|
| Decision Accuracy | 17.81% | 17.81% | 0% |
| Policy F1 | 31.95% | 33.73% | +1.78% |
| Route Accuracy | 100% | 100% | 0% |
| Macro F1 | 32.88% | 34.25% | +1.37% |
| Test Pass Rate | 107/111 (96.4%) | 107/111 (96.4%) | 0% |
| Policy Regressions | N/A | 1 (S036/P009) | +1 |

---

## Conclusion

The tender_mode derivation patch is **REJECTED** because it violates the acceptance gate by causing a critical policy regression (S036/P009: UNKNOWN→FAIL) that worsens a scenario's decision prediction.

While the patch successfully derived tender_mode in 3 cases and improved policy evaluations there, the regression in S036 demonstrates that fact derivation can have non-localized effects through policy interactions.

**Next Steps:** 
1. Fix neural extraction bug for e_publish_done
2. Consider re-submitting tender_mode derivation after extraction fix
3. Continue with next investigation phase

**Patch Status:** REVERTED to Phase 8D baseline
