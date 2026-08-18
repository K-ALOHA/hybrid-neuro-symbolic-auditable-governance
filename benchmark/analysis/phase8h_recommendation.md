# Phase 8H Recommendation

## Selected Next Intervention

**RECOMMENDED_NEXT_INTERVENTION: EXTRACTION_FIX**

## Supporting Evidence

### Adjudication Counts
- CORRECT_ENGINE: 27 (21.3%) — Engine is mostly working
- INPUT_INSUFFICIENT: 84 (66.1%) — Missing facts are the primary issue
- GOLD_AMBIGUOUS: 15 (11.8%) — Benchmark semantics need review
- INCORRECT_ENGINE: 1 (0.8%) — Only 1 engine bug found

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
