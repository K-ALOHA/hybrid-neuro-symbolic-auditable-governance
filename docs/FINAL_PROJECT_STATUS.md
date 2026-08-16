# Final Project Status

## 1. What was implemented
- Hybrid neuro-symbolic governance pipeline with neural extraction and symbolic policy evaluation.
- Deterministic decision synthesis for procurement governance.
- Audit trail and persistent audit store.
- Benchmark generator, schema, and evaluation pipeline.

## 2. Policies implemented
- P001 GeM compliance and routing
- P002 direct purchase ceilings and waivers
- P003 purchase committee approvals
- P004 split procurement controls
- P005 related procurement analysis
- P006 open tender requirements
- P007 limited tender controls
- P008 single-source and proprietary procurement
- P009 e-procurement evidence
- P010 procurement process evidence
- P011 GeM and PTS exceptions

## 3. Evidence handling
- Evidence bundles and conflict detection
- Missing evidence results in INSUFFICIENT_EVIDENCE or ESCALATE
- Provenance attached to policy outcomes

## 4. Decision mechanism
- Deterministic synthesis using policy status, missing evidence, and conflicts
- Final outcomes: PROCEED, REJECT, ESCALATE, INSUFFICIENT_EVIDENCE, CONDITIONALLY_ALLOWED

## 5. Audit mechanism
- Hash-chained append-only audit store
- Audit agent records policy and decision trace information

## 6. Benchmark size
- 120 total benchmark scenarios
- 30 scenarios in the test split

## 7. Test-set size
- 30 scenarios used for evaluation

## 8. Baselines
- LLM-only
- RAG + LLM
- Symbolic-only
- Neuro-Symbolic

## 9. Metrics
- Policy precision, recall, F1
- Policy condition accuracy
- Procurement route accuracy
- Final decision accuracy
- Missing evidence detection
- Conflict detection
- Unsupported decision rate
- Counterfactual consistency
- Average latency

## 10. Ablation
- Full Neuro-Symbolic
- Without symbolic verification
- Without evidence checking
- Without policy interaction reasoning

## 11. Known limitations
- LLM-only and RAG+LLM are deterministic local stubs when no external API is configured.
- Results are repository-backed and source-grounded, not claims of universal production correctness.

## 12. Test status
- Import smoke checks passed in the project .venv.
- Runtime pipeline smoke checks passed.
- Benchmark structural checks passed.
- Pytest was used when available; otherwise the existing runtime verification path was used and documented.

## 13. How to run the project
1. cd to the repo root.
2. Activate the project venv: ./.venv/bin/activate
3. Start the app: python app.py

## 14. How to run evaluation
1. cd to the repo root.
2. Activate the project venv.
3. Run the benchmark evaluation logic or inspect the saved files in benchmark/results.
