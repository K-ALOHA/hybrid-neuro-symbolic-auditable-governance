# Phase 8G — Policy Status Error Decomposition

## Executive summary

This phase traces policy-status mismatches to the policy engine itself, not to the final decision controller, and validates the gold-fact oracle before making any causal claims.

- Total canonical test policies evaluated: 180
- Total policy-status mismatches: 127
- Scenarios with mismatches: 67/73
- Route accuracy: 100%
- Gold-fact oracle: INVALID
- Dominant bottleneck: policy-status evaluation and missing-fact gating

## Final diagnostic result

PHASE_8G_DIAGNOSTIC_COMPLETE
TOTAL_POLICY_EVALUATIONS: 180
TOTAL_POLICY_MISMATCHES: 127
GOLD_FACT_ORACLE: INVALID
DOMINANT_BOTTLENECK: POLICY_STATUS_EVALUATION_AND_MISSING_FACT_GATING
RECOMMENDED_NEXT_STEP: Fix fact/evidence acquisition for missing procedural facts or align benchmark semantics; do not modify decision control as the primary fix
PRODUCTION_CODE_CHANGED: NO

## Why the gold-fact oracle is invalid

The Phase 8F gold-fact oracle was based on a schema mismatch.

The benchmark gold files contain entries such as:

- `ground_truth.applicable_policies`
- `ground_truth.policy_statuses`
- `ground_truth.procurement_route`
- `ground_truth.final_decision`
- `ground_truth.policy_evaluations`

They do not contain a `ground_truth.facts` structure. PolicyEngine expects a runtime facts dictionary where keys such as `purchase_committee_formed`, `e_procurement_used`, `gem_exception_valid`, and `procurement_route` are present and often wrapped as dicts like `{ "value": ... }`.

This means the gold-fact oracle was not a valid input to `PolicyEngine.evaluate_one()` or `PolicyEngine.evaluate_all()`; it was a policy-status summary, not a fact bundle. The result is therefore not valid evidence about extraction quality.

## Mismatch decomposition

### Classification totals

| Category | Count | Interpretation |
| --- | ---: | --- |
| `LEGITIMATE_UNKNOWN` | 111 | Required procedural facts are absent; engine correctly preserves UNKNOWN |
| `BENCHMARK_SEMANTIC_MISMATCH` | 14 | Gold uses a status/scope convention not backed by the registry contract |
| `GOLD_CONFLICT` | 2 | Frozen gold directly contradicts the registry-backed engine behavior |

### Most affected policies

| Policy | Count |
| --- | ---: |
| `P010` | 46 |
| `P007` | 26 |
| `P003` | 24 |
| `P009` | 13 |
| `P001` | 6 |
| `P006` | 6 |
| `P011` | 4 |
| `P002` | 1 |
| `P005` | 1 |

## Key evidence

1. Route accuracy remains 100%, which isolates the error from route selection.
2. The largest category is `LEGITIMATE_UNKNOWN`, indicating the engine correctly refuses to assert PASS/FAIL when required facts are missing.
3. The gold-fact oracle does not supply the schema needed by the engine, so it cannot be used as a valid extraction diagnostic.
4. The problem is concentrated in procedural fact gaps such as committee approvals, e-procurement status, tender mode, bidder count, and outside-GeM evidence.

## Conclusion

The dominant bottleneck is not final decision control and not valid route selection. It is the policy-status evaluation path under missing-fact conditions, plus a subset of benchmark semantic mismatches where gold labels do not align with the registry-backed semantics.

The correct next step is to improve the fact/evidence acquisition layer for the missing procedural requirements or align the benchmark semantics with the registry, rather than changing decision_controller.py or production policy semantics during this diagnostic stage.

## Production status

- Production code changes: No
- Benchmark inputs changed: No
- Gold labels changed: No
- Policy registry semantics changed: No
