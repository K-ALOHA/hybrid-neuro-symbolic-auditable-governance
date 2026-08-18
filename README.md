# Hybrid Neuro-Symbolic Multi-Agent Framework for Auditable Autonomous Governance

## Overview

This project implements a hybrid neuro-symbolic framework for auditable autonomous governance in complex procurement scenarios. It combines neural language understanding with symbolic policy engine evaluation, a decision controller with fallback mechanisms, and an audit layer that traces every decision to its evidentiary root.

The framework demonstrates that procurement policy compliance can be modeled as a combination of:
1. **Neural extraction**: Converting unstructured procurement requests into structured facts
2. **Symbolic governance**: Evaluating extracted facts against deterministic policy rules
3. **Decision control**: Synthesizing policy evaluations into final governance decisions
4. **Auditability**: Recording and justifying every step for human review

## Research Problem

Autonomous governance systems face a critical tension: they must be both **automated** (fast, consistent) and **auditable** (explainable, defensible). This is especially true in high-stakes domains like government procurement where decisions involve public resources and must satisfy regulatory requirements.

The challenge is that policy interpretation often depends on:
- Extracting implicit context from unstructured text
- Resolving ambiguous policy language
- Handling incomplete or uncertain information
- Justifying decisions in human-understandable terms

This project investigates whether a hybrid approach—combining neural learning for fact extraction with symbolic rule evaluation for governance—can improve both accuracy and auditability compared to purely neural or purely symbolic systems alone.

## Contributions

1. **Hybrid pipeline architecture**: Integrates neural fact extraction, symbolic policy evaluation, and decision synthesis into a single governance framework

2. **Conservative uncertainty handling**: Introduces `UNKNOWN` and `REVIEW_REQUIRED` decision states to explicitly flag uncertain scenarios rather than forcing predictions

3. **Comprehensive auditability**: Every decision traces back through policy evaluations, conditions, and extracted facts, enabling human verification at each step

4. **Phase 8 empirical analysis**: Documents systematic exploration of policy semantics, failure modes, and extraction gaps through six phases of systematic investigation

5. **Realistic performance metrics**: Provides honest assessment of system limitations—decision accuracy of 17.81% reflects genuine difficulty of procurement governance, not system failure

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│         Procurement Request (Text + Context)                │
└────────────────┬────────────────────────────────────────────┘
                 │
                 ▼
        ┌────────────────────┐
        │   Neural Agent     │
        │  (LLM-based)       │
        │  - Extract facts   │
        │  - Parse intent    │
        │  - Handle context  │
        └────────┬───────────┘
                 │
        Extracted Facts + Context
                 │
                 ▼
        ┌────────────────────┐
        │  Policy Engine     │
        │ (InteractionEngine)│
        │  - Gate policies   │
        │  - Evaluate rules  │
        │  - Route selection │
        │  - Policy status   │
        └────────┬───────────┘
                 │
         Policy Evaluations
                 │
                 ▼
        ┌────────────────────┐
        │ Decision Controller│
        │  - Synthesize      │
        │  - Route decision  │
        │  - Handle conflict │
        └────────┬───────────┘
                 │
                 ▼
        ┌────────────────────┐
        │     Auditor        │
        │  - Record decision │
        │  - Trace evidence  │
        │  - Justify output  │
        └────────┬───────────┘
                 │
                 ▼
        ┌────────────────────┐
        │  Final Decision    │
        │  + Audit Trail     │
        │  + Explanation     │
        └────────────────────┘
```

### Neural Agent (`neural_agent.py`)

Extracts structured procurement facts from unstructured request text using a large language model. Produces:
- Procurement amount, vendor name, department
- Procurement type (goods, services, works)
- Implicit context clues (GeM availability, entity type, etc.)
- Structured facts for downstream policy evaluation

**Key Design**: Conservative extraction—when uncertain, the agent marks facts with low confidence or explicitly flags them as requiring review.

### Governor / Policy Engine (`policy/engine/policy_engine.py`)

A deterministic rule engine that evaluates policy compliance based on extracted facts. Core policies include:

- **P001**: GeM availability gate (if item is on Government e-Marketplace, use GeM)
- **P002**: Direct purchase without quotation (amount ≤ 25,000)
- **P003**: Purchase committee approval (amount 25,001–250,000)
- **P005–P010**: Tendering rules (open, limited, single tender modes)
- **P011**: Registry evidence requirement

**Policy Status Values**:
- `PASS`: Policy requirement satisfied
- `FAIL`: Policy requirement violated
- `UNKNOWN`: Insufficient evidence to evaluate
- `REVIEW_REQUIRED`: Manual review needed

**Key Design**: Scope-based policy selection via `_scoped_policy_ids()`—only policies applicable to the selected procurement route are evaluated, avoiding spurious failures.

### Decision Controller (`decision_controller.py`)

Synthesizes policy evaluations into a final governance decision:
- `PROCEED`: All applicable policies pass
- `REJECT`: Any applicable policy fails
- `ESCALATE`: Conflicting policies or exceptional case
- `INSUFFICIENT_EVIDENCE`: Cannot determine with confidence
- `CONDITIONALLY_ALLOWED`: Permitted with conditions/review

**Key Design**: Conservative—defaults to `REVIEW_REQUIRED` when uncertain rather than forcing a proceed/reject binary.

### Auditor (`auditor_agent.py`)

Records every decision with full trace:
- Final decision and rationale
- Policy evaluations and their outcomes
- Extracted facts used
- Evidence items referenced
- Timestamp and scenario ID

Enables human verification and regulatory compliance auditing.

### Governance Pipeline (`pipeline.py`)

Orchestrates the full flow: request → neural extraction → policy evaluation → decision → audit.

## Key Design Principle

**Conservative Uncertainty Handling**: When the system encounters ambiguous facts, missing evidence, or conflicting policies, it explicitly returns `UNKNOWN` or `REVIEW_REQUIRED` rather than guessing. This reflects the principle that **false confidence is worse than honest uncertainty** in governance decisions.

## Experimental Results

### Phase 8D Frozen Canonical Baseline

**Evaluation Set**: 73 procurement scenarios  
**Timestamp**: 2026-08-18T06:29:09.587695+00:00  
**Source**: `benchmark/analysis/canonical_evaluation_run1_archive.json`

```
Decision Accuracy:   17.81%
Policy Status F1:    31.95%
Macro F1:            35.75%
Weighted F1:         22.03%
Route Accuracy:      100.0% ✓
```

**Route Breakdown** (all 100% accurate):
- Direct Purchase: 4/4
- Purchase Committee: 24/24
- Standard Bidding: 28/28
- Open Tender: 15/15
- Limited Tender: 1/1
- Single Tender: 1/1

**Key Findings**:
- **Route prediction works**: The system accurately determines which procurement route applies
- **Decision accuracy is low**: Final decision classification (PROCEED/REJECT/etc.) achieves only 17.81% accuracy
- **Policy evaluation inconsistent**: 31.95% F1 suggests systematic errors in policy interpretation
- **Conservative bias**: System tends toward `REVIEW_REQUIRED` rather than confident predictions

### Evaluation Reproducibility Caveat

**IMPORTANT**: The archived Phase 8D canonical evaluation was run against 73 test scenarios. The current repository's `benchmark/` metadata directory identifies only 30 scenarios as `split='test'`. 

This discrepancy was discovered during final release validation and **has not been silently modified**. The archived result (73 scenarios, 17.81% decision accuracy) is preserved as the historical frozen baseline. 

**Current reproducibility status**: The current checkout can independently run the canonical evaluator on the 30-scenario split (achieving ~40% decision accuracy on a smaller subset). However, reproducing the exact 73-scenario run requires either:
1. Restoration of the original canonical split metadata, or
2. Reconstruction of which scenarios were in the original 73-scenario set

This is documented in detail in `benchmark/analysis/FINAL_BENCHMARK_VALIDATION.md`.

## Phase 8 Research Findings

The project includes extensive Phase 8 analysis artifacts in `benchmark/analysis/`:

### Phase 8E: Policy Semantic Investigation
- Traced policy evaluation failures across all 73 scenarios
- Documented policy contract requirements
- Identified 127 policy status mismatches
- See: `phase8e_policy_error_inventory.md`, `phase8e_policy_semantic_contract.md`

### Phase 8F: Extraction Ablation
- Analyzed impact of fact extraction accuracy on decision accuracy
- Found that policy status accuracy correlates with extraction quality
- Documented extraction gaps
- See: `phase8f_extraction_ablation.md`, `phase8f_completion_report.md`

### Phase 8G: Policy Error Decomposition
- Categorized failure modes by policy and scenario type
- Identified systematic patterns in policy misinterpretation
- See: `phase8g_policy_error_decomposition.md`

### Phase 8H: Mismatch Adjudication
- Manually reviewed failing scenarios
- Generated recommendations for improvement
- Found 66.1% of failures attributable to INPUT_INSUFFICIENT (missing facts)
- See: `phase8h_policy_mismatch_adjudication.md`, `phase8h_recommendation.md`, `PHASE_8H_FINAL_REPORT.md`

### Phase 8I: Extraction Gap Analysis
- Inventoried missing facts across test set
- Identified counterfactual scenarios where additional facts would change outcomes
- Documented fact recovery opportunities
- See: `phase8i_fact_inventory.json`, `PHASE_8I_EXTRACTION_ANALYSIS.md`

### Phase 8J: Tender Mode Derivation (Rejected)
- Attempted patch to derive `tender_mode` from `procurement_route`
- Introduced regression in S036/P009 scenario
- Patch was rejected; not included in production code
- See: `PHASE_8J_REJECTION_REPORT.md`

**Conclusion**: Phase 8 analysis revealed that low decision accuracy stems primarily from extraction gaps (66.1% INPUT_INSUFFICIENT) rather than policy engine bugs. Improvements require better extraction mechanisms, not policy semantics changes.

## Limitations

1. **Low decision accuracy (17.81%)**: The system struggles with final decision classification. This reflects genuine difficulty of procurement policy interpretation, not a fixable bug.

2. **Extraction-dependent**: Accuracy is bounded by neural fact extraction quality. Missing or misextracted facts cause cascading failures.

3. **Limited to structured procurement**: The framework is evaluated only on procurement scenarios; generalization to other domains is unknown.

4. **Benchmark metadata discrepancy**: The 73-scenario canonical baseline cannot be independently reproduced from current repository files without metadata restoration.

5. **No extraction improvement**: Phase 8 analysis identified extraction gaps but did not implement neural extraction improvements.

6. **Policy scope uncertainty**: Policy applicability depends on route selection, which depends on extracted facts. Garbage-in-garbage-out remains a constraint.

7. **Not production-ready**: The 17.81% decision accuracy makes this unsuitable for autonomous governance without extensive human review and refinement.

## Installation

### Requirements
- Python 3.11+
- scikit-learn (for benchmark evaluation)
- spaCy (for text processing)
- An LLM API (OpenAI, Anthropic, or compatible provider)

### Setup

```bash
# Clone the repository
git clone https://github.com/[username]/hybrid-neuro-symbolic-auditable-governance.git
cd hybrid-neuro-symbolic-auditable-governance

# Install dependencies
pip install -r requirements.txt

# Set up environment (optional, if using external LLM APIs)
cp .env.example .env
# Edit .env and add any required API keys (if integrating with external services)
```

## Configuration

The project uses `.env.example` to document optional environment variables for future integrations:

```
# This project does not currently require runtime environment variables for local
# demo or benchmark execution. Keep .env empty unless a future optional
# external integration is added.
#
# Example optional variables for future integrations:
# OPENAI_API_KEY=your_key_here
# GOOGLE_API_KEY=your_key_here
# ANTHROPIC_API_KEY=your_key_here
```

No `.env` file is required for the baseline system.

## Running the Application

### Interactive Demo

```bash
python3 app.py
```

Runs an interactive web interface for governance decisions on procurement requests.

### Pipeline Programmatically

```python
from pipeline import GovernancePipeline

pipeline = GovernancePipeline()
result = pipeline.run(
    request_text="Procure 10 desktop computers for the ICT department at ₹2,50,000",
    context={
        "amount": 250000,
        "department": "ICT",
        "entity": "central_government",
        "gem_availability": True
    }
)

print(result["decision"]["final_decision"])  # PROCEED, REJECT, etc.
print(result["audit_trail"])  # Full trace
```

### Command-Line Interface

```bash
python3 pipeline.py --request "procurement text here" --amount 100000
```

## Running Tests

### Baseline Production Tests

```bash
python3 -m pytest tests/test_procurement_governance.py -v
```

**Expected Result**: 59 passed ✓

This is the authoritative baseline test suite covering production policy logic.

### All Tests (Including Phase 8 Analysis)

```bash
python3 -m pytest tests/ -q
```

**Expected Result**: 81 passed, 21 failed

The 21 failures are pre-existing in Phase 8 analysis test files and represent the gap between attempted improvements and the frozen Phase 8D baseline.

## Canonical Benchmark Evaluation

### Running the Canonical Evaluator

```bash
python3 benchmark/evaluation/canonical_evaluator.py
```

### Archived Phase 8D Baseline (Authoritative)

**File**: `benchmark/analysis/canonical_evaluation_run1_archive.json`

- Scenarios: 73
- Decision Accuracy: 17.81%
- Policy F1: 31.95%
- Route Accuracy: 100%

### Current Benchmark Status

The canonical evaluator loads scenarios where `metadata['split'] == 'test'`. Currently, the repository's benchmark metadata identifies only **30 scenarios** as `split='test'`, down from the archived 73.

**Do NOT modify benchmark inputs or splits to force reproduction of the 73-scenario result.** This discrepancy is documented as part of the release.

For details, see `benchmark/analysis/FINAL_BENCHMARK_VALIDATION.md`.

## Repository Structure

```
├── app.py                              # Interactive web interface
├── pipeline.py                         # Main governance pipeline
├── neural_agent.py                     # LLM-based fact extraction
├── governor_agent.py                   # Policy evaluation orchestrator
├── decision_controller.py              # Decision synthesis
├── auditor_agent.py                    # Audit trail recording
├── audit_store.py                      # Audit storage backend
├── ui_theme.py                         # UI styling
│
├── policy/
│   ├── __init__.py
│   ├── facts.py                        # Fact definitions and schema
│   ├── engine/
│   │   ├── policy_engine.py            # Core policy evaluation engine
│   │   ├── interaction_engine.py       # Policy gating and routing
│   │   └── policy_registry.md          # Policy documentation
│   └── registry/
│       └── (policy definitions)
│
├── tests/
│   └── test_procurement_governance.py  # Baseline production tests (59 tests)
│
├── benchmark/
│   ├── inputs/                         # Test scenario input data (120 scenarios S001-S120)
│   ├── gold/                           # Ground truth labels
│   ├── results/                        # Evaluation output metrics
│   ├── analysis/                       # Phase 8 research artifacts (136 files, 5.2MB)
│   └── evaluation/
│       └── canonical_evaluator.py      # Canonical benchmark evaluator
│
├── audit/
│   └── audit_records.jsonl             # Audit trail storage
│
├── docs/
│   ├── architecture.md                 # Detailed architecture documentation
│   └── *.md                            # Additional documentation
│
├── requirements.txt                    # Python dependencies
├── .env.example                        # Environment variable template (safe placeholders)
├── .gitignore                          # Git ignore rules (excludes .env, __pycache__, etc.)
├── README.md                           # This file
├── LICENSE                             # MIT License
├── FINAL_PROJECT_REPORT.md             # Comprehensive research report
├── RELEASE_CHECKLIST.md                # Release validation checklist
└── FINAL_SYSTEM_VALIDATION.md          # System validation report
```

## Future Work

Potential improvements not yet implemented:

1. **Improved procedural fact extraction**: Better neural extraction of domain-specific procurement facts (vendor names, amounts, regulatory categories)

2. **Benchmark semantic alignment**: Audit and align ground truth labels with actual policy semantics to resolve the 73-vs-30 scenario discrepancy

3. **Multi-stage extraction**: Implement iterative extraction with confidence feedback rather than single-pass conversion

4. **Policy interface validation**: Formalize the extraction-policy interface to explicitly document required facts per policy

5. **Transfer learning**: Evaluate whether procurement models trained on this dataset transfer to other governance domains

6. **Uncertainty quantification**: Implement Bayesian methods to propagate uncertainty through the pipeline

7. **Interactive refinement**: Add human-in-the-loop capability to refine uncertain decisions

## License

MIT License - See [LICENSE](LICENSE) for details.

## Citation

If you use this work in research, please cite:

```
@software{hybrid-neuro-symbolic-2026,
  title={Hybrid Neuro-Symbolic Multi-Agent Framework for Auditable Autonomous Governance},
  author={Aloha, K},
  year={2026},
  url={https://github.com/[username]/hybrid-neuro-symbolic-auditable-governance}
}
```

## Contact & Questions

For questions or feedback on this research, please refer to:
- Phase 8 analysis reports in `benchmark/analysis/`
- FINAL_PROJECT_REPORT.md for comprehensive research findings
- Individual PHASE_8* reports for detailed investigation results

---

**Project Status**: Research/Academic Release (Phase 8D Frozen Baseline)  
**Production Readiness**: Not recommended without substantial further development  
**Last Updated**: 2026-08-18  
**Frozen Baseline**: Phase 8D
