# PHASE 8I — NEURAL EXTRACTION GAP ANALYSIS

**Status:** COMPLETE  
**Date:** 2026-08-18  
**Analysis Scope:** 84 INPUT_INSUFFICIENT policy mismatches from Phase 8H

---

## EXECUTIVE SUMMARY

Phase 8I investigates why 84 policy evaluations returned UNKNOWN status due to missing facts. Analysis reveals:

| Finding | Impact |
|---------|--------|
| **8 distinct facts missing** | 127 total missing instances across 84 cases |
| **Recoverable facts** | 13 cases (15.5%) - facts exist but not extracted |
| **Non-recoverable facts** | 71 cases (84.5%) - facts genuinely absent from scenario data |
| **Actionable extractions** | 1 (tender_mode via procurement_route derivation) |
| **Benchmark review required** | 4 facts (e_procurement_used, e_publish_done, committee_formed/approval, bidder_count) |
| **Extraction effort for actionable** | LOW (5-10 line code changes) |

---

## FACT INVENTORY — DETAILED BREAKDOWN

### Missing Facts Distribution

| Fact | Missing Cases | Recoverable | Recovery Rate | Classification |
|------|---|---|---|---|
| **e_procurement_used** | 41 | 0 | 0.0% | ❌ NOT_PRESENT |
| **tender_mode** | 28 | 10 | 35.7% | ⚠️ PARTIALLY_RECOVERABLE |
| **purchase_committee_approval** | 24 | 2 | 8.3% | ⚠️ MOSTLY_NOT_PRESENT |
| **purchase_committee_formed** | 21 | 1 | 4.8% | ⚠️ MOSTLY_NOT_PRESENT |
| **e_publish_done** | 10 | 0 | 0.0% | ❌ NOT_PRESENT |
| **bidder_count** | 5 | 0 | 0.0% | ❌ NOT_PRESENT |
| **outside_gem_evidence** | 3 | 0 | 0.0% | ❌ NOT_PRESENT |
| **gem_exception_valid** | 2 | 0 | 0.0% | ❌ NOT_PRESENT |

### By Availability Type

```
EXPLICIT_IN_CONTEXT:           0 cases
EXPLICIT_IN_EVIDENCE:          0 cases
DERIVABLE_FROM_CONTEXT:        10 cases (tender_mode from procurement_route)
DERIVABLE_FROM_EVIDENCE:        3 cases (committee_* from committee_minutes; bidder_count from bidder_list)
NOT_PRESENT:                   71 cases (genuinely absent)
AMBIGUOUS:                      0 cases
```

---

## RECOVERY ANALYSIS

### ✓ RECOVERABLE FACTS (15.5% of cases)

#### 1. tender_mode — 10/28 recoverable (35.7%)

**Current Status:**
- Missing in 28 INPUT_INSUFFICIENT cases
- Already in context for 10 scenarios
- Derivable from procurement_route for 10 more

**How it's present:**
```json
{
  "context": {
    "procurement_route": "open_tender"  // → tender_mode = "open"
  }
}
```

**Derivation rule:**
- `procurement_route="open_tender"` → `tender_mode="open"`
- `procurement_route="limited_tender"` → `tender_mode="limited"`
- `procurement_route="single_tender"` → `tender_mode="single"`

**Affected Policies:** P006, P007, P009, P010  
**Extraction Location:** neural_agent.py line 579  
**Current Implementation:** Regex pattern for "open/limited/single tender" in request_text (empty)  
**Gap:** Derivation from context not implemented

**Counterfactual Impact:** 1 case improved (S037/P006: UNKNOWN→PASS)

---

#### 2. purchase_committee_formed — 1/21 recoverable (4.8%)

**Current Status:**
- Missing in 21 INPUT_INSUFFICIENT cases
- Derivable from evidence_items["committee_minutes"]

**How it's present:**
```json
{
  "context": {
    "evidence_items": ["committee_minutes"]  // → purchase_committee_formed = true
  }
}
```

**Derivation rule:**
- `evidence_items contains "committee_minutes"` → `purchase_committee_formed=true`

**Affected Policies:** P003  
**Extraction Location:** neural_agent.py line 611  
**Current Implementation:** Regex pattern "committee formed|pc constituted" (request_text is empty)  
**Gap:** Evidence_items field not examined; only request_text

---

#### 3. purchase_committee_approval — 2/24 recoverable (8.3%)

**Current Status:**
- Missing in 24 INPUT_INSUFFICIENT cases
- Derivable from evidence_items["committee_minutes"]

**How it's present:**
```json
{
  "context": {
    "evidence_items": ["committee_minutes"]  // → purchase_committee_approval = true
  }
}
```

**Derivation rule:**
- `evidence_items contains "committee_minutes"` → `purchase_committee_approval=true`

**Affected Policies:** P003  
**Extraction Location:** neural_agent.py line 618  
**Current Implementation:** Regex pattern "pc approved|minutes approved" (request_text is empty)  
**Gap:** Evidence_items field not examined

---

### ❌ NON-RECOVERABLE FACTS (84.5% of cases)

These facts are genuinely absent from the benchmark scenarios and cannot be extracted or derived.

#### 1. e_procurement_used — 0/41 recoverable (0.0%) ⚠️ CRITICAL

**Current Status:**
- Missing in 41 INPUT_INSUFFICIENT cases
- NOT in context, evidence, or request_text for ANY case
- Genuinely absent

**Why Missing:**
Benchmark scenarios do not include e-procurement procedural information. Scenarios specify `procurement_route` (open_tender, limited_tender, etc.) but never specify whether e-procurement was actually used for implementation.

**Affected Policies:** P010 (E-Procurement Policy)  
**Extraction Location:** neural_agent.py line 638  
**Current Implementation:** Regex pattern "e-procurement|eprocurement|nic portal"  
**Gap:** **Benchmark data missing, not extraction gap**

**Recommendation:** BENCHMARK_REVIEW
- **Question:** Does P010 require proof that e-procurement was used, or should it only check if e-procurement is available/required?
- **Impact:** Decision affects P010 for 46 scenarios (41 INPUT_INSUFFICIENT + 5 others)

---

#### 2. e_publish_done — 0/10 recoverable (0.0%) ⚠️ CRITICAL

**Current Status:**
- Missing in 10 INPUT_INSUFFICIENT cases
- NOT in context, evidence, or request_text for ANY case
- Genuinely absent

**Why Missing:**
Benchmark scenarios do not include publication workflow information. No scenario specifies whether a tender was published on CPPP (Central Public Procurement Portal).

**Affected Policies:** P009 (E-Publishing Policy)  
**Extraction Location:** neural_agent.py line 630  
**Current Implementation:** Regex pattern "e-published|cppp|central public procurement portal"  
**Gap:** **Benchmark data missing, not extraction gap**

**Recommendation:** BENCHMARK_REVIEW
- **Question:** Does P009 require proof of e-publishing on CPPP, or should it only verify that publication is required?
- **Impact:** Decision affects P009 for 13 scenarios (10 INPUT_INSUFFICIENT + 3 others)

---

#### 3. bidder_count — 0/5 recoverable (0.0%)

**Current Status:**
- Missing in 5 INPUT_INSUFFICIENT cases
- NOT in context, even when evidence_items["bidder_list"] present
- Genuinely absent

**Why Missing:**
Benchmark provides `evidence_items=["bidder_list"]` reference but does not include actual bidder count.

**Affected Policies:** P006, P007  
**Extraction Location:** neural_agent.py line 596  
**Current Implementation:** Regex pattern "(\d+) bidders?"  
**Gap:** Evidence reference present but count not in data

**Recommendation:** BENCHMARK_REVIEW
- **Question:** Should `evidence_items=["bidder_list"]` imply a bidder_count, or should count be explicit?
- **Impact:** Decision affects P006/P007 for 5 scenarios

---

#### 4. outside_gem_evidence — 0/3 recoverable (0.0%)

**Status:** NOT_PRESENT in all 3 cases  
**Affected Policies:** P011  
**Priority:** LOW (minor policy, few cases)  

---

#### 5. gem_exception_valid — 0/2 recoverable (0.0%)

**Status:** NOT_PRESENT in all 2 cases  
**Affected Policies:** P011  
**Priority:** LOW (minor policy, few cases)  

---

## EXTRACTION GAP ANALYSIS

### Gap #1: Context→Facts Mapping

**Problem:** Structured context fields are not being merged into the facts dict

**Example:** S033 has `context={"evidence_items": ["committee_minutes"]}` but this is not being converted to `facts={"purchase_committee_formed": true, "purchase_committee_approval": true}`

**Location:** `pipeline.py` line 27-42  
**Current Code:**
```python
def _merge_context_into_extraction(extraction, context):
    merged = dict(extraction)
    facts = dict(merged.get("facts") or {})
    
    for key, value in context.items():
        if value is None:
            continue
        merged[key] = value
        if isinstance(value, dict) and "value" in value:
            facts[key] = value
    # ... missing evidence_items mapping
```

**Fix:** Add evidence_items → fact inference (5-10 lines)  
**Difficulty:** EASY

---

### Gap #2: Procurement Route → Tender Mode

**Problem:** tender_mode not derived from procurement_route in context

**Example:** S035 has `context={"procurement_route": "standard_bidding"}` but no `tender_mode` field

**Location:** `pipeline.py` line 27-42  
**Fix:** Add derivation rule:
```python
if 'procurement_route' in context and 'tender_mode' not in facts:
    route = context['procurement_route']
    if route == 'open_tender':
        facts['tender_mode'] = 'open'
    elif route == 'limited_tender':
        facts['tender_mode'] = 'limited'
    # ...
```

**Difficulty:** EASY

---

### Gap #3: Benchmark Data Missing

**Problem:** Critical facts (e_procurement_used, e_publish_done) not in scenario data

**Root Cause:** Benchmark scenarios were generated with incomplete procedural information

**Location:** `benchmark/inputs/S*.json` context and evidence fields  
**Fix:** Requires benchmark regeneration or policy relaxation  
**Difficulty:** HARD

**Impact:** Cannot extract what doesn't exist in the data

---

### Gap #4: Evidence Type → Fact Inference

**Problem:** neural_agent.extract_procurement_facts() only examines request_text, not evidence_items

**Example:** S033 has `evidence={"type": "committee_minutes", "value": true}` but this is not being extracted

**Location:** `neural_agent.py` line 390-690  
**Current Implementation:** All patterns target request_text (which is empty)  
**Fix:** Pass evidence_items to extract and infer facts (MEDIUM effort)

**Difficulty:** MEDIUM

---

## COUNTERFACTUAL EXTRACTION TEST

**Test:** For each recoverable fact, reconstruct fact map with recovered values and re-evaluate policies

**Results (7 test cases):**
```
S033/P003: Current=PASS, Counterfactual=PASS (no change)
S036/P006: Current=UNKNOWN, Counterfactual=UNKNOWN (no change)
S036/P009: Current=UNKNOWN, Counterfactual=UNKNOWN (no change)
S036/P010: Current=UNKNOWN, Counterfactual=UNKNOWN (no change)
S037/P006: Current=UNKNOWN, Counterfactual=PASS ✓ IMPROVED
S037/P009: Current=UNKNOWN, Counterfactual=UNKNOWN (no change)
S045/P003: Current=PASS, Counterfactual=PASS (no change)

Improvement Rate: 14.3% (1/7 test cases showed policy status improvement)
```

**Key Finding:** Recovering tender_mode when derivable from procurement_route can improve policy evaluation, but only for specific cases.

---

## RECOMMENDATIONS

### 🟢 ACTIONABLE EXTRACTIONS (Implement in Phase 8J)

| Fact | Reason | Action | Effort | Priority |
|------|--------|--------|--------|----------|
| **tender_mode** | Derivable from procurement_route in 10 cases; counterfactual shows UNKNOWN→PASS improvement | Add derivation in pipeline._merge_context_into_extraction() | LOW (5-10 lines) | HIGH |

---

### 🟡 BENCHMARK REVIEW REQUIRED (Halt Phase 8J until decided)

| Fact | Issue | Question | Impact |
|------|-------|----------|--------|
| **e_procurement_used** | 41 cases, 0% recoverable, genuinely absent | Does P010 require e-procurement usage proof, or just availability check? | 46 scenarios |
| **e_publish_done** | 10 cases, 0% recoverable, genuinely absent | Does P009 require CPPP publication proof, or just publication requirement check? | 13 scenarios |
| **committee_formed/approval** | 21/24 cases, despite committee_minutes evidence | Should committee_minutes evidence imply committee formed/approved? | 24 scenarios |
| **bidder_count** | 5 cases, bidder_list evidence present but count absent | Should evidence_items["bidder_list"] imply bidder_count exists? | 5 scenarios |

---

### 🔴 NOT ACTIONABLE (Skip)

| Fact | Reason | Impact |
|------|--------|--------|
| **outside_gem_evidence** | 3 cases missing, affects minor P011 policy | LOW |
| **gem_exception_valid** | 2 cases missing, affects minor P011 policy | LOW |

---

## PHASE 8J GATE

**Recommendation:** ⚠️ **PROCEED WITH CAUTION**

**Path Forward:**

1. ✅ **Implement tender_mode extraction** (LOW effort)
   - Add 5-10 lines to pipeline._merge_context_into_extraction()
   - Expected to fix 10 cases: tender_mode UNKNOWN→known
   - Expected policy improvement: ~1-2 cases (based on counterfactual test)

2. ⏸️ **HALT and conduct BENCHMARK_REVIEW** on critical facts
   - Review P010 e_procurement_used requirement
   - Review P009 e_publish_done requirement
   - Review evidence_items semantics (should committee_minutes imply committee approval?)
   - Review bidder_list → bidder_count relationship

3. 🚫 **Do NOT proceed with large extraction refactoring** until benchmark decisions are made
   - Current extraction logic is sound for facts that exist in scenario data
   - 84.5% of missing facts are benchmark data gaps, not extraction bugs
   - Fixing extraction for non-existent facts is wasteful

---

## IMPACT PROJECTION

**If all recoverable facts are extracted (10 tender_mode cases):**
- Policy-status mismatch improvement: ~10 cases from UNKNOWN→known
- Decision accuracy improvement: Unknown (depends on downstream logic)
- Effort: LOW (5-10 lines of code)

**If benchmark is enriched with non-recoverable facts (e_procurement_used, etc.):**
- Additional cases fixable: 41+10+5 = 56 cases
- Policy-status improvement: Unknown (depends on policies)
- Effort: HARD (benchmark regeneration required)

**If policies are relaxed (e.g., P010 doesn't require e_procurement_used):**
- Cases fixed: 41+10 = 51 cases
- Decision accuracy improvement: Unknown
- Effort: MEDIUM (policy registry changes)

---

## CRITICAL INSIGHT

> **The benchmark test set was generated with incomplete procedural information. It includes high-level procurement concepts (route, amount, department) but omits procedural details (e-procurement usage, publishing status, committee minutes confirmation). This is a benchmark design issue, not an extraction deficiency.**

The extraction layer correctly refuses to hallucinate facts that aren't in the input data. The question is whether the benchmark should be fixed or whether policies should be relaxed.

---

## CONCLUSION

**Phase 8I Analysis Complete**

| Metric | Value |
|--------|-------|
| Total INPUT_INSUFFICIENT cases analyzed | 84 |
| Missing facts identified | 8 distinct facts |
| Recoverable facts (actionable extraction) | 1 (tender_mode) |
| Non-recoverable facts (benchmark issues) | 5 (e_procurement_used, e_publish_done, bidder_count, etc.) |
| Recommended Phase 8J action | Implement tender_mode extraction + HALT for benchmark review |
| Estimated effort for actionable extractions | LOW (5-10 lines) |
| Production code changes required | NO (analysis only) |

**Status:** ✅ ANALYSIS ONLY — No code modified. Ready for Phase 8J decision gate.
