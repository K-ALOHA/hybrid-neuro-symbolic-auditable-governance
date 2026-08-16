# Implementation Audit — HNS-MAG Procurement Governance

**Date:** 2026-08-15  
**Scope:** Audit of existing repository before neuro-symbolic procurement extension.

## Current Architecture

```
User Input (Streamlit)
        ↓
NeuralAgent (neural_agent.py) — spaCy NER + regex extraction
        ↓
GovernorAgent (governor_agent.py) — symbolic enterprise rules (budget/CFO/vendor)
        ↓
DecisionController (decision_controller.py) — APPROVE / ESCALATE / REJECT
        ↓
AuditorAgent (auditor_agent.py) — hash-chained audit trail
        ↓
PersistentAuditStore (audit_store.py) — append-only JSONL
```

The system is a **flat Python monolith** with a Streamlit frontend (`app.py`), no separate backend server, and no existing policy registry.

## Existing Components (Working)

| Component | File | Status |
|-----------|------|--------|
| Streamlit UI | `app.py` | Working — pipeline orchestration, agent cards, audit viewer |
| UI Theme | `ui_theme.py` | Working — dark enterprise theme, governance score |
| Neural extraction | `neural_agent.py` | Working — amount, department, vendor via spaCy + regex |
| Symbolic governor | `governor_agent.py` | Working — 3 enterprise rules (budget, CFO, vendor) |
| Decision synthesis | `decision_controller.py` | Working — hard/soft rule precedence |
| Audit trail | `auditor_agent.py` | Working — sequential trail + merkle root |
| Persistent store | `audit_store.py` | Working — SHA-256 hash chain |
| Demo scenarios | `demo_scenarios.py` | Working — 5 enterprise scenarios |
| Performance eval | `performance_eval.py` | Working — basic metrics on demo scenarios |

## Reusable Components

- **NeuralAgent** — extend with procurement fact schema (GeM, urgency, etc.)
- **GovernorAgent** — wrap new PolicyEngine; retain enterprise rules for non-procurement
- **DecisionController** — extend outcome enum; map legacy APPROVE→PROCEED
- **AuditorAgent / audit_store** — extend payload with policy_results, evidence
- **app.py UI layout** — reuse agent cards, pipeline tracker, decision hero
- **performance_eval.py** — extend for benchmark metrics
- **ui_theme.py** — reuse styling for policy trace panels

## Missing Components

| Phase | Component | Priority |
|-------|-----------|----------|
| 2 | Policy registry (`policy/registry/`) | Critical |
| 3 | Generic policy engine | Critical |
| 4 | Policy interaction engine | Critical |
| 5 | Procurement decision outcomes (5 types) | Critical |
| 6 | Extended fact extraction | High |
| 7 | Evidence model + conflict detection | High |
| 8–10 | Benchmark (120 scenarios, splits) | High |
| 11 | Baseline evaluators (LLM/RAG/Symbolic/NS) | High |
| 12 | Full metrics suite | High |
| 13 | Ablation runners | Medium |
| 14 | Automated pytest suite | High |
| 15 | UI policy trace integration | Medium |
| 16 | Extended audit fields | Medium |
| 17 | Evaluation dashboard | Medium |

## Files to Modify

- `neural_agent.py` — add procurement facts with confidence/source_span
- `governor_agent.py` — integrate PolicyEngine + InteractionEngine
- `decision_controller.py` — new outcomes, deterministic precedence
- `auditor_agent.py` — record policy_results, evidence, source_references
- `audit_store.py` — verify chain integrity helper
- `app.py` — policy evaluation trace, procurement pipeline labels
- `performance_eval.py` — delegate to benchmark evaluation
- `demo_scenarios.py` — keep existing; benchmark is separate
- `requirements.txt` — add pytest, jsonschema

## Files to Add

```
policy/registry/{policies.json,schema.json,sources.json}
policy/engine/{registry_loader,condition_evaluator,evidence,policy_engine,interaction_engine}.py
pipeline.py
benchmark/schema/scenario_schema.json
benchmark/generate_scenarios.py
benchmark/evaluation/{baselines,metrics,ablation,run_evaluation}.py
benchmark/splits.json
tests/test_*.py
docs/FINAL_AUDIT.md
```

## Known Risks

1. **Source verification** — GFR/Manual thresholds not fully digitized in repo; unverified conditions marked `TODO_SOURCE_VERIFICATION`.
2. **No LLM API** — LLM-only and RAG baselines use heuristic stubs unless API key provided.
3. **Flat structure** — new modules under `policy/` and `benchmark/` to avoid breaking imports.
4. **Backward compatibility** — enterprise demo scenarios must still produce APPROVE/ESCALATE/REJECT.
5. **Currency** — existing system uses INR (₹); procurement policies use INR thresholds per GFR.

## Integration Strategy

- Detect procurement context via keywords (GeM, tender, procurement, purchase committee) or explicit `domain=procurement`.
- Run **enterprise rules** for finance demo scenarios; run **procurement policy engine** when domain detected.
- Decision controller merges both rule sets with procurement precedence for procurement requests.
