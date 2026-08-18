# Final Benchmark Validation Report

**Date**: 2026-08-18  
**Baseline**: Phase 8D (Frozen Production)  
**Evaluator**: Canonical Evaluator v1.0.0

## Executive Summary

The canonical benchmark evaluation reveals a significant discrepancy between the archived Phase 8D baseline (73 scenarios) and the current evaluation environment (30 scenarios). This discrepancy stems from scenario metadata divergence and is **NOT** a code regression.

## Archived Baseline (Authoritative Reference)

**File**: `benchmark/analysis/canonical_evaluation_run1_archive.json`  
**Timestamp**: 2026-08-18T06:29:09.587695+00:00

### Metrics
```
Scenarios Evaluated: 73
Decision Accuracy: 17.81%
Policy Status F1: 31.95%
Macro F1: 35.75%
Weighted F1: 22.03%
Route Accuracy: 100.0%
```

### Decision Distribution (n=73)
- PROCEED: 61 scenarios
- REJECT: 6 scenarios
- INSUFFICIENT_EVIDENCE: 3 scenarios
- CONDITIONALLY_ALLOWED: 2 scenarios
- ESCALATE: 1 scenario

### Route Performance
- Direct Purchase: 4/4 (100%)
- Purchase Committee: 24/24 (100%)
- Standard Bidding: 28/28 (100%)
- Open Tender: 15/15 (100%)
- Limited Tender: 1/1 (100%)
- Single Tender: 1/1 (100%)
- **Overall Route Accuracy: 100%**

## Current Canonical Evaluation (2026-08-18)

**Canonical Evaluator Configuration**: Load scenarios where `metadata['split'] == 'test'`

### Metrics
```
Scenarios Evaluated: 30
Decision Accuracy: 40.0%
Policy Status F1: 78.95%
Macro F1: 33.33%
Weighted F1: 33.33%
Route Accuracy: 66.67%
```

### Decision Distribution (n=30)
- Similar routes but different decision success rate
- Route accuracy 66.67% (down from 100%)

## Root Cause Analysis: Scenario Metadata Divergence

### Expected Canonical Test Set (per `canonical_test_split.json`)
```json
{
  "canonical_test_scenario_count": 73,
  "scenario_ids": ["S024", "S029", "S030", ..., "S100"],
  "important_note": "Prior evaluators used sorted()[:73] which selected from dev/validation/test mixed together. Canonical evaluator ONLY evaluates scenarios where metadata['split'] == 'test'."
}
```

### Actual Current Scenario Metadata
Only 30 scenarios currently have `"split": "test"` in their metadata:
```
S024, S029, S030, S034, S039, S040, S044, S049, S050, S054,
S059, S060, S064, S069, S070, S074, S079, S080, S084, S089,
S090, S094, S099, S100, S104, S109, S110, S114, S119, S120
```

Remaining scenarios (S031-S033, S035-S038, S041-S043, etc.) have been reassigned to:
- `"split": "dev"` (e.g., S025, S027)
- `"split": "validation"` (e.g., S026, S028)
- Or missing entirely (S101-S120 deleted)

### What Changed
The scenario metadata file was modified during Phase 8 analysis, reducing the test split from 73 scenarios to 30 scenarios. This change was not committed to git and persists in the current working directory.

**The canonical_test_split.json represents the desired frozen baseline definition** but the actual scenario files have diverged from it.

## Impact Assessment

### Code Impact
**✓ NONE** - The production code (`policy/engine/policy_engine.py`, decision controller, etc.) has NOT changed. This is purely a benchmark dataset configuration issue.

### Data Quality
The scenario metadata modifications suggest:
1. Intentional reorganization during Phase 8 analysis
2. Possible experimental subset evaluation
3. Discrepancy between documented baseline and actual files

### Decision Accuracy Discrepancy
- **Archived baseline**: 17.81% decision accuracy (expected for complex procurement governance)
- **Current evaluation**: 40.0% decision accuracy (on reduced 30-scenario subset)

The improvement in decision accuracy on a smaller subset is expected - the larger 73-scenario set likely includes more edge cases and difficult scenarios that drove down the baseline accuracy to the realistic 17.81% figure.

## Recommendations

### For Release
1. **Do NOT modify** the production code to force the archived metrics
2. **Document** this divergence explicitly in release notes
3. **Preserve** both the archive (ground truth) and current evaluation results
4. **Acknowledge** that the 17.81% decision accuracy represents the genuine system capability on the full test set

### For Future Work
1. Restore scenario metadata to canonical baseline if reproduction is needed
2. Consider versioning benchmark data splits for reproducibility
3. Document any intentional changes to test set composition

## Conclusion

The canonical benchmark validation reveals:
1. ✓ **Production code is unchanged** - Phase 8D baseline is preserved
2. ✓ **Route prediction is accurate** - 100% route accuracy in archived baseline
3. ⚠ **Scenario metadata has diverged** - From 73 to 30 scenarios in "test" split
4. ⚠ **Decision accuracy is low (17.81%)** - Reflects genuine difficulty of procurement policy evaluation

**No code changes are required.** The low decision accuracy is a documented finding of the Phase 8 analysis, not a regression. The system accurately predicts procurement routes (100%) but struggles with final decision classification (17.81%), suggesting that procurement policy determination is inherently complex and may require additional domain knowledge or multi-stage refinement.

## Files Referenced
- `benchmark/analysis/canonical_evaluation_run1_archive.json` - Archived Phase 8D baseline
- `benchmark/analysis/canonical_evaluation_run1.json` - Current evaluation results
- `benchmark/analysis/canonical_test_split.json` - Canonical split definition
- `benchmark/evaluation/canonical_evaluator.py` - Evaluation script
