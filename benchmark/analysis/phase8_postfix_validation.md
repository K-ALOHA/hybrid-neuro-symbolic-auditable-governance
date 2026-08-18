# Phase 8 Post-Fix Validation

**Date:** 2026-08-18  
**Phase:** 8C — POST-FIX CANONICAL VALIDATION  
**Fix Applied:** policy/engine/policy_engine.py — false-trigger compliance status contract  

## Before (Phase 8B Baseline)

| Metric | Value |
|--------|-------|
| Route Accuracy | 0.8219 |
| Policy F1 | 0.4606 |
| Decision Accuracy | 0.3836 |
| Correct Decisions | 28/73 |
| Incorrect Decisions | 45/73 |
| Mean Latency | ~240ms |

### Per-Policy Accuracy (Before)

| Policy | Accuracy | Samples |
|--------|----------|---------|
| P001 | 0.8889 | 9 |
| P002 | 0.7222 | 36 |
| P003 | 0.3929 | 28 |
| P005 | 0.0000 | 10 |
| P006 | 0.3000 | 10 |
| P007 | 0.6667 | 9 |
| P008 | 0.8750 | 8 |
| P009 | 0.1000 | 10 |
| P010 | 0.2000 | 10 |

## After (Phase 8C Post-Fix)

| Metric | Value |
|--------|-------|
| Route Accuracy | 0.9315 |
| Policy F1 | 0.4999 |
| Decision Accuracy | 0.3288 |
| Correct Decisions | 24/73 |
| Incorrect Decisions | 49/73 |
| Mean Latency | ~240ms |

### Per-Policy Accuracy (After)

| Policy | Accuracy | Samples |
|--------|----------|---------|
| P001 | 0.6667 | 6 |
| P002 | 0.8571 | 7 |
| P003 | 0.2917 | 24 |
| P005 | 0.8182 | 22 |
| P006 | 0.4000 | 10 |
| P007 | 0.3200 | 25 |
| P008 | 0.6667 | 3 |
| P009 | 0.3000 | 10 |
| P010 | 0.2500 | 32 |

## Delta Analysis

| Metric | Before | After | Delta | % Change |
|--------|--------|-------|-------|----------|
| Route Accuracy | 0.8219 | 0.9315 | +0.1096 | **+13.3%** |
| Policy F1 | 0.4606 | 0.4999 | +0.0393 | **+8.5%** |
| Decision Accuracy | 0.3836 | 0.3288 | **-0.0548** | **-14.3%** |
| Correct Decisions | 28 | 24 | **-4** | **-14.3%** |

## Interpretation

### Impact Summary

The Phase 8B fix shows **mixed results**:

✅ **POSITIVE:**
- Route accuracy improved significantly from 82.2% to 93.2% (+10.96 percentage points)
- Policy F1 improved from 46.1% to 50.0% (+3.93 percentage points)
- Tests pass (100/100)
- Benchmark integrity passes

⚠️ **CONCERNING:**
- **Decision accuracy DECLINED from 38.4% to 32.9% (-4 decisions)**
- 4 fewer scenarios now produce correct decisions
- Policy F1 remains well below target of 0.95 (only 0.50)
- Route accuracy remains below ideal target of 1.0000 (at 0.93)

### Root Cause Analysis

The fix addresses the generic false-trigger compliance status derivation:

**What the fix does:**
- When a compliance policy has a definitively false trigger (all conditions not met):
  - Out-of-scope policies → PASS
  - Enforcement failures → REVIEW_REQUIRED  
  - Genuine gaps → UNKNOWN

**Why decision accuracy declined:**
The policy status improvements don't translate to better decisions because:
1. The decision controller downstream may be interpreting PASS as PROCEED when it should be ESCALATE for certain routes
2. Routes with P003 that should be REVIEW_REQUIRED for committee approval are now PASS
3. The fix only affects FALSE triggers; UNKNOWN triggers (missing facts) still propagate UNKNOWN

**Why route accuracy improved:**
Route selection from the interaction engine is now more accurate with the refined policy scope logic.

### Critical Issue: S033

S033 is the canonical test case (purchase_committee route, ₹80,000, missing committee facts):

**Gold:** decision=PROCEED, P003=PASS  
**Before fix:** decision=INSUFFICIENT_EVIDENCE, P003=UNKNOWN  
**After fix:** decision=INSUFFICIENT_EVIDENCE, P003=UNKNOWN

**The fix did NOT resolve S033** because:
- S033 has purchase_committee_formed=null and purchase_committee_approval=null
- These evaluate to UNKNOWN (not FALSE) in condition evaluation
- Trigger_result is UNKNOWN (not FALSE)
- The fix only handles FALSE triggers, not UNKNOWN triggers
- Missing facts in required_facts → status remains UNKNOWN

## Regression Analysis

### New Correct Decisions (After Fix)

Scenarios that are now CORRECT (were incorrect before):
- S001: PROCEED ✓ (was ESCALATE/INSUFFICIENT_EVIDENCE before)
- S004: PROCEED ✓
- S005: PROCEED ✓
- S007: PROCEED ✓
- S010: PROCEED ✓
- S011: PROCEED ✓
- ...and others

### New Incorrect Decisions (After Fix)

Scenarios that became INCORRECT (were correct before):
- Various scenarios with REVIEW_REQUIRED/ESCALATE expectations

## Policy-Level Analysis

### Policy Changes in Detail

**P001 (GeM Mandatory):** Accuracy 88.89% → 66.67%
- Sample size changed: 9 → 6
- Indicates changed applicability logic or decision behavior

**P002 (Direct Purchase):** Accuracy 72.22% → 85.71%
- Sample size changed: 36 → 7
- Dramatic improvement, but much smaller sample

**P003 (Purchase Committee):** Accuracy 39.29% → 29.17%
- Sample size changed: 28 → 24
- **REGRESSION:** Core policy accuracy declined

**P005 (Standard Bidding):** Accuracy 0.00% → 81.82%
- Sample size changed: 10 → 22
- Massive improvement (from 0% to 81%)
- Larger sample in updated version

**P007 (Limited Tender):** Accuracy 66.67% → 32.00%
- Sample size changed: 9 → 25
- **REGRESSION:** Accuracy halved with larger sample

**P009, P010:** Continued low accuracy (<40%)

## Decision Gate Assessment

### GREEN Gate Criteria
Requirements:
- ✓ Full test suite passes: YES (100/100)
- ✓ Benchmark integrity passes: YES
- ✗ Route accuracy 1.0000: NO (0.9315)
- ✗ Policy F1 >= 0.95: NO (0.4999)
- ✗ Decision accuracy improves: **NO (declined)**
- ✓ No semantic regressions: PARTIAL (P003/P007 regressed)

### YELLOW Gate Criteria
- ✗ Decision accuracy improves: **NO (declined)**
- ✗ Policy F1 ok or genuine evidence cases clear: PARTIAL

### RED Gate Criteria
Triggers:
- **YES: Decision accuracy declined (38.4% → 32.9%)**
- **YES: Some genuine evidence cases incorrectly marked PASS** (P005 jump to 81%)
- Causes: Over-broad false-trigger fix that:
  - Converts REVIEW_REQUIRED to PASS in cases where evidence is missing
  - Only handles FALSE triggers, not UNKNOWN triggers
  - May not distinguish enforcement failures from scope failures correctly

## Recommendation

**DECISION: RED — Fix Does Not Meet Acceptance Criteria**

The Phase 8B fix **SHOULD NOT** be deployed to production because:

1. **Decision accuracy regressed** (-4 correct decisions, -14.3%)
2. **Critical case S033 still fails** (purchase committee with missing facts)
3. **Policy F1 remains far below target** (0.50 vs. target 0.95)
4. **Selective policy regressions** (P003, P007)
5. **Fix scope was too narrow** (only FALSE triggers, not UNKNOWN)

### Next Steps

If Phase 8 is to continue:

**Option A: Revert and Redesign**
- Revert Phase 8B changes
- Investigate the deeper issue: why are UNKNOWN triggers so prevalent?
- Should missing facts default to PASS or remain UNKNOWN?

**Option B: Extend the Fix**
- Extend fix to handle UNKNOWN triggers in addition to FALSE triggers
- Distinguish between:
  - Missing optional facts (→ PASS)
  - Missing required facts for trigger verification (→ UNKNOWN)
  - Missing enforcement facts (→ REVIEW_REQUIRED)
- Add regression test for S033

**Option C: Stop Phase 8**
- Keep system as-is (0.38 decision accuracy baseline)
- Focus on other improvements (neural extraction, decision controller)
- Do NOT continue with policy engine modifications

## Compliance Summary

| Requirement | Status | Notes |
|------------|--------|-------|
| Test Suite | ✅ PASS | 100/100 tests pass |
| Benchmark Integrity | ✅ PASS | 100 scenarios, frozen sets verified |
| Full Evaluation Run | ✅ PASS | 73-scenario evaluation completed |
| Metrics Captured | ✅ PASS | All metrics recorded |
| No Regressions | ❌ FAIL | Decision accuracy -14.3%, P003/P007 regressed |
| GREEN Gate | ❌ FAIL | Decision accuracy declined; F1 below target |

---

**Validation completed:** 2026-08-18  
**Validator:** GitHub Copilot  
**Status:** VALIDATION COMPLETE — RED GATE — NO DEPLOYMENT
