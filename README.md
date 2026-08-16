# Hybrid Neuro-Symbolic Multi-Agent Framework for Auditable Autonomous Governance

Author: K Aloha

GitHub: https://github.com/K-ALOHJ

## 1. Project Overview

This project investigates a hybrid governance architecture that combines neural language-based interpretation, symbolic policy evaluation, multi-agent coordination, explicit decision synthesis, and auditable logging. The architectural aim is not to treat a language model as the sole authority for governance decisions, but to separate interpretation from enforcement.

In practice, the system uses:

- neural extraction of procurement and governance facts from natural-language requests
- symbolic policy and interaction logic grounded in a policy registry
- multi-agent roles for extraction, governance evaluation, audit review, and final decision synthesis
- explicit decision-context construction before final authorization
- append-only audit records for traceability and reproducibility

The core problem is that LLM-only systems can produce plausible responses while still lacking:

- explicit policy enforcement
- deterministic governance constraints
- clear route legality checks
- traceability across intermediate decisions
- reproducibility of the decision process
- auditable evidence and policy provenance

This repository addresses that gap by separating neural interpretation from symbolic governance and final decision authorization. It is best understood as a research prototype and governance demonstrator, not as a production legal or compliance system.

---

## 2. Research Motivation

Governance decisions require more than a fluent language response. A request may be interpreted with high confidence, but without explicit policy logic, route validation, authority checks, and evidence sufficiency criteria, the final decision can be inconsistent, opaque, and difficult to defend.

The implemented workflow is conceptually:

Request
→ Neural interpretation
→ Policy evaluation
→ Governance verification
→ Decision gate
→ Audit trail

The project treats the neural component as an interpreter and fact extractor rather than as the sole authority over procurement governance decisions. In other words, the language model supports understanding, while the symbolic layer and deterministic decision controller impose the actual governance structure.

This is especially important in procurement and administrative decision settings, where the output is not only a recommendation but a constrained governance decision with policy consequences.

---

## 3. Research Contribution

The repository implements several concrete contributions that are reflected in the code and benchmark artifacts.

### A. Hybrid neural-symbolic governance

The project combines neural extraction with deterministic symbolic policy evaluation. Facts such as procurement route, amount, department, vendor, and procedural requirements are extracted from text and then verified against the policy registry and governance logic.

### B. Multi-agent governance

The repository implements distinct agent roles that are visible in the architecture and code:

- Neural Agent: extracts structured facts and intent from natural-language requests
- Governor Agent: evaluates symbolic policy and governance conditions
- Auditor Agent: validates decision traceability and audit integrity
- Decision Controller: synthesizes the final governance outcome from normalized context

### C. Explicit governance decision context

The project constructs a normalized decision context that captures the reasoning state before the final decision is produced. This includes fields such as:

- procurement route
- route legality
- exception status
- authority requirement
- authority verification
- conditional approval requirement
- policy statuses
- evidence sufficiency

This separation is important because it distinguishes route/legal interpretation from final authorization.

### D. Auditable decision synthesis

Final decisions are generated from explicit governance context rather than from unconstrained free-form language generation. The repository includes audit storage and audit trail logic to record the structured decision path and preserve evidence of how the decision was produced.

### E. Frozen benchmark evaluation

The repository includes the benchmark inputs, gold labels, evaluation scripts, metrics, baselines, ablation artifacts, and error analysis. These are retained as research evidence and are intentionally not rewritten or optimized beyond the repository's current state.

The benchmark is therefore useful for reproducibility and comparison, even while clearly documenting its current limitations.

---

## 4. Architecture

```mermaid
flowchart TD
    subgraph Neural["Neural Layer"]
        U["User / Procurement<br/>Request"]
        N["Neural Agent"]
        F["Structured Facts<br/>Normalized Request"]
    end

    subgraph Symbolic["Symbolic Governance Layer"]
        G["Governor Agent"]
        P["Policy Engine"]
        R["Policy Registry"]
        E["Evidence Evaluation"]
        Ctx["Normalized Governance<br/>Context"]
    end

    subgraph Decision["Decision Layer"]
        DC["Decision Controller"]
        D1["procurement_route"]
        D2["route_is_legal"]
        D3["is_exception_route"]
        D4["authority_required"]
        D5["authority_verified"]
        D6["conditional_approval_required"]
        D7["policy_statuses"]
        D8["evidence_sufficient"]
        OUT["Final Governance<br/>Decision"]
        P1["PROCEED"]
        P2["CONDITIONALLY_ALLOWED"]
        P3["ESCALATE"]
        P4["REJECT"]
    end

    subgraph Audit["Audit Layer"]
        AUD["Auditor"]
        AS["Audit Store"]
        TRACE["Auditable Decision<br/>Trace"]
    end

    subgraph Eval["Evaluation Layer"]
        B["Benchmark Dataset"]
        S["Scenario Inputs<br/>+ Gold Labels"]
        V["Evaluation"]
        A["Neuro-Symbolic / LLM-only<br/>RAG+LLM / Symbolic-only"]
        M["Metrics + Error Analysis<br/>+ Ablation"]
    end

    U --> N
    N --> F
    F --> G

    G --> P
    G --> R
    G --> E

    P --> Ctx
    R --> Ctx
    E --> Ctx

    Ctx --> DC
    DC --> D1
    DC --> D2
    DC --> D3
    DC --> D4
    DC --> D5
    DC --> D6
    DC --> D7
    DC --> D8
    DC --> OUT

    OUT --> P1
    OUT --> P2
    OUT --> P3
    OUT --> P4

    OUT --> AUD
    AUD --> AS
    AS --> TRACE

    B --> S
    S --> V
    V --> A
    A --> M
    V -. benchmark comparison .-> DC

    D2 -->|"Policy failure"| P4
    D8 -->|"Insufficient/conflicting evidence"| P3
    D4 -->|"Authority required + not verified"| P3
    D3 -->|"Legal exception + verified authority"| P2
    D2 -->|"Legal non-exception + PASS"| P1
```

Requests are interpreted by the neural layer and converted into structured governance facts. The symbolic layer evaluates those facts against registered policies and evidence constraints. A normalized governance context then feeds the decision controller, which applies route legality, authority, evidence, and policy-status precedence before producing the final governance outcome. The audit layer preserves the resulting decision trace.

### Key architectural idea

- Neural layer: interpretation and extraction
- Symbolic layer: policy and governance enforcement
- Decision layer: deterministic decision synthesis
- Audit layer: traceability and provenance
- Evaluation layer: reproducible comparison against baselines

---

## Demo

The interactive research prototype is exposed through the existing Streamlit application:

```bash
PYTHONPATH=. .venv/bin/python -m streamlit run app.py --server.headless true --server.port 8501
```

> Screenshot capture was not completed in this environment because browser automation is unavailable here. No PNG/JPG files were fabricated or added to the repository. The live dashboard remains the source of truth for the existing interface.

## What the Demo Demonstrates

The implemented demo is designed to show only the features that are actually present in the codebase:

- neural extraction of governance-relevant information from natural-language requests
- symbolic policy evaluation against the policy registry and rule engine
- evidence-aware governance checks and route/legal evaluation
- normalized decision context before final synthesis
- route legality, authority verification, and policy-status handling
- deterministic decision synthesis across governance outcomes
- auditable decision trail with provenance and persistence

---

## 5. Decision Model

The project uses a constrained set of governance decision categories that are represented in the implementation and benchmark artifacts:

- PROCEED
- CONDITIONALLY_ALLOWED
- ESCALATE
- REJECT

These categories reflect different governance states:

- policy compliance or non-compliance
- route legality
- exception routing
- authority verification
- evidence sufficiency
- final authorization decision

The repository does not define an arbitrarily large decision taxonomy beyond the implemented governance model. The emphasis is on deterministic, explainable decision synthesis grounded in policy and evidence, rather than on unconstrained text generation.

---

## 6. Procurement Governance Example

The benchmark domain is procurement governance. At a conceptual level, the system evaluates different route types such as:

- direct_purchase
- limited_tender
- single_tender
- purchase_committee

These route types carry different governance implications. A route may be a valid procurement mechanism, an exception pathway, or an authority-sensitive route. Route legality, authority verification, and evidence sufficiency are therefore central to the decision outcome.

The project is designed to differentiate between a route being recognized in the text and that route being legally and procedurally acceptable in the governance context. This is a core reason the decision model includes route legality and authority verification as explicit parts of the normalized context.

---

## 7. Technology Stack

The repository currently uses the following technologies and components:

- Python
- Streamlit for the demo interface
- pytest for regression testing
- JSON-based policy registry and schema files
- deterministic symbolic policy engine and interaction logic
- benchmark and evaluation framework
- append-only audit trail storage

This is the actual technology footprint reflected in the repository. The project is not built around a separate production backend framework or external API deployment layer in the current codebase.

---

## 8. Repository Structure

```text
.
├── app.py
├── audit_store.py
├── auditor_agent.py
├── decision_controller.py
├── demo_scenarios.py
├── governor_agent.py
├── neural_agent.py
├── performance_eval.py
├── pipeline.py
├── ui_theme.py
├── requirements.txt
├── .gitignore
├── .env.example
├── policy/
│   ├── __init__.py
│   ├── facts.py
│   ├── registry/
│   │   ├── policies.json
│   │   ├── schema.json
│   │   └── sources.json
│   └── engine/
│       ├── __init__.py
│       ├── condition_evaluator.py
│       ├── evidence.py
│       ├── interaction_engine.py
│       ├── policy_engine.py
│       └── registry_loader.py
├── benchmark/
│   ├── generate_scenarios.py
│   ├── run_project_evaluation.py
│   ├── splits.json
│   ├── schema/
│   │   └── scenario_schema.json
│   ├── inputs/
│   ├── gold/
│   ├── evaluation/
│   │   ├── ablation.py
│   │   ├── baselines.py
│   │   ├── metrics.py
│   │   └── run_evaluation.py
│   └── results/
├── audit/
│   └── audit_records.jsonl
├── docs/
│   ├── BENCHMARK_AUDIT.md
│   ├── FINAL_PROJECT_STATUS.md
│   ├── IMPLEMENTATION_AUDIT.md
│   ├── README_CHECKLIST.md
│   └── REPOSITORY_PACKAGING_AUDIT.md
├── tests/
│   └── test_procurement_governance.py
└── ...
```

This structure reflects the project's current state: source code, policy logic, benchmarks, tests, and documentation are maintained as separate concerns.

---

## 9. Installation

The repository is installed using the project dependency list in `requirements.txt`.

```bash
python -m pip install -r requirements.txt
```

If working inside a virtual environment is preferred, the repository supports that pattern as well:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

The exact dependency set is defined in the repository and should be used rather than introducing unverified additions.

---

## 10. Run the Demo

The demo interface is implemented in the Streamlit application:

```bash
PYTHONPATH=. .venv/bin/python -m streamlit run app.py
```

The interface allows the user to:

- submit a governance or procurement request
- inspect structured extraction results
- review policy evaluation
- view governance decision synthesis
- inspect the audit trail and decision trace

This is the primary demonstration of the end-to-end research pipeline in the repository.

---

## 11. Run Tests

The repository test suite is run with:

```bash
PYTHONPATH=. .venv/bin/python -m pytest -q
```

The current repository verification result is:

- 59 passed

This should be read as the repository's current verification status, not as a universal guarantee of correctness beyond the tested scope.

---

## 12. Reproduce the Benchmark

The benchmark runner is defined in the project root and can be executed with:

```bash
PYTHONPATH=. .venv/bin/python benchmark/run_project_evaluation.py
```

The benchmark currently evaluates:

- policy identification
- procurement route prediction
- final decision prediction
- baseline comparison
- ablation-related artifacts

The evaluation script uses the frozen benchmark inputs and gold labels stored in the repository under `benchmark/inputs` and `benchmark/gold`.

---

## 13. Benchmark Results

The benchmark result values currently present in the repository are as follows.

| System | Precision | Recall | F1 | Route Accuracy | Decision Accuracy |
| --- | ---: | ---: | ---: | ---: | ---: |
| Neuro-Symbolic | 1.0000 | 1.0000 | 1.0000 | 0.6667 | 0.4000 |
| LLM-only | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.3333 |
| RAG+LLM | 0.8333 | 0.8667 | 0.8444 | 0.0000 | 0.3333 |
| Symbolic-only | 0.2278 | 0.3667 | 0.2476 | 0.1333 | 0.0000 |

These values are the ones currently recorded in the repository's benchmark artifacts and should be treated as the frozen benchmark evidence for this project state.

---

## 14. Results Interpretation

The current benchmark evidence shows an important and honest distinction:

- The Neuro-Symbolic system achieves perfect policy identification metrics in the frozen benchmark.
- The same system does not achieve high final decision accuracy.
- The remaining gap is concentrated in route selection and downstream final decision synthesis.

This is a key finding: policy identification performance can be strong even when route correctness and final governance decision correctness remain limited. In other words, the project demonstrates that policy recognition is not the same as final governance authorization.

This is not a failure of the entire architecture, but it is an important limitation of the current benchmark state and route/decision synthesis layer. The repository explicitly documents this rather than overstating the result.

---

## 15. V1 → V5 Development Evolution

The project has evolved through multiple development and validation stages, including architectural and governance-context improvements. The repository records a progression involving:

- early pipeline construction
- structured extraction and policy evaluation
- deterministic route and policy models
- normalized decision-context development
- authority and exception handling refinement
- V5 route legality and decision gate modeling

The development history demonstrates an emphasis on explicit decision contexts, route legality, authority verification, and evidence sufficiency rather than on ad hoc LLM decisions. However, the benchmark artifacts also show that the frozen benchmark metrics did not improve beyond the recorded repository state. This is documented as an integrity-preserving result rather than being hidden.

---

## 16. Error Analysis

The repository contains an explicit error analysis that highlights the remaining benchmark failure families. The two dominant patterns are:

### Purchase committee route failures

The system can occasionally select a route such as `direct_purchase` when the frozen benchmark expectation is a `purchase_committee` route.

### Limited tender decision failures

The route may be identified correctly in some cases but the final governance decision still differs from the frozen gold expectation. This indicates that downstream route-to-decision synthesis remains a bottleneck even when policy identification remains perfect.

The repository therefore suggests that the primary challenge is not broad policy recognition, but route legality and final decision synthesis under the frozen benchmark semantics.

See `benchmark/results/error_analysis.md` for the repository's recorded analysis.

---

## 17. Ablation / Baselines

The benchmark includes multiple baseline comparisons to help isolate the contribution of the hybrid architecture:

- LLM-only
- RAG+LLM
- Symbolic-only
- Neuro-Symbolic

These baselines are included to assess the value of combining neural interpretation with symbolic governance logic. The repository does not present statistical claims beyond the actual benchmark outputs recorded in its evaluation artifacts.

---

## 18. Auditability

A major design goal of the project is auditability. The architecture explicitly preserves structured intermediate outputs, policy IDs, evidence status, governance context, and decision traces. This is important because governance-oriented AI systems should be inspectable and explainable, not merely expressive.

The repository includes audit functionality and persistent audit storage to preserve the decision trail in a form suitable for inspection and review.

---

## 19. Limitations

This project is intentionally presented with clear limitations.

- The benchmark is a frozen research benchmark, not a universal production dataset.
- The current evaluation set includes 30 scenarios in the test split.
- The project is focused on procurement governance rather than general governance across all domains.
- Route extraction and route-to-decision synthesis remain imperfect.
- Final decision accuracy is currently 40% in the frozen benchmark.
- The project is not presented as real-world legal or compliance software.
- The implementation depends on the policy registry and governance model defined in this repository.
- The benchmark results should not be generalized beyond the evaluated domain and benchmark semantics.

This section is essential for research credibility and technical review.

---

## 20. Future Work

The repository supports several plausible future research directions, without overpromising result improvements:

- broader governance domains
- larger benchmark datasets
- improved route extraction models
- stronger formal route legality reasoning
- richer evidence provenance and conflict handling
- human-in-the-loop approval flows
- calibrated uncertainty and risk modeling
- temporal policy version management
- adversarial governance testing
- improved causal and constraint reasoning

These are research directions, not claims of completion.

---

## 21. Research Reproducibility

The repository preserves the core research artifacts needed for inspection and reproduction:

- benchmark inputs
- benchmark gold labels
- benchmark evaluation scripts
- metrics
- ablation artifacts
- error analysis
- tests
- policy registry and schemas

This makes the project inspectable as a reproducible research artifact rather than merely as a demonstration prototype.

---

## 22. Demo

The project includes a Streamlit demonstration that makes the pipeline interactive. A user can provide a natural-language request, inspect extraction results, evaluate the symbolic governance status, review the final decision, and check the audit trail.

Conceptually, the demo follows this flow:

Example request
→ extracted facts and route candidates
→ applicable policy checks
→ governance and evidence context
→ final decision synthesis
→ audit record

The demo is intended to make the governance pipeline understandable to both technical and non-technical reviewers without implying that the system is production-ready.

---

## 23. Project Status

Status: Research prototype / academic project

The current repository state supports the following conclusions:

- core hybrid governance pipeline implemented
- Streamlit demonstration implemented
- policy registry and symbolic engine present
- regression suite passing
- frozen benchmark reproducible
- benchmark limitations documented
- not intended as production legal/compliance software

---

## 24. Master's / Research Relevance

This project is relevant to a master's-level or research portfolio because it demonstrates a set of practical technical capabilities:

- neuro-symbolic AI design
- multi-agent system organization
- policy-grounded reasoning
- deterministic decision synthesis
- auditability and traceability
- structured benchmark evaluation
- ablation analysis
- error analysis and research diagnosis
- reproducible software engineering

This is valuable technical evidence for evaluating an applied AI system in a governance or decision-support setting, particularly when the emphasis is on reasoning structure and system accountability rather than on unsupported deployment claims.

---

## 25. License

License: MIT

This repository is released under the MIT License by K Aloha.

---

## 26. Citation

If this work is used in academic research or project evaluation, please cite the repository and project documentation. The project is authored by K Aloha and published on GitHub at https://github.com/K-ALOHJ.

A formal publication citation is intentionally left as a placeholder because no publication metadata is currently included in the repository.

---

## Summary

This project is best understood as a research prototype for hybrid governance reasoning: it combines neural extraction, symbolic policy evaluation, decision synthesis, and auditability in a single system. The current benchmark artifacts preserve the real evidence of the repository's present performance, including the fact that policy identification is strong while final route and decision synthesis remain limited. This is an honest and technically defensible position for a research repository and a strong foundation for further investigation and portfolio presentation.
