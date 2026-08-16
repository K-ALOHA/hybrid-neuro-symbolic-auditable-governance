# README Preparation Checklist

## 1. Project title
Hybrid Neuro-Symbolic Multi-Agent Framework for Auditable Autonomous Governance

## 2. One-paragraph abstract
This repository presents a hybrid governance framework that combines neural extraction, symbolic policy evaluation, deterministic decision synthesis, and auditability for procurement and governance decision support. The system is designed to ground decisions in explicit policy and evidence checks while preserving an auditable decision trail.

## 3. Research problem
Procurement and governance decisions often require interpretation of natural-language requests, structured policy evaluation, evidence sufficiency checks, and traceable administrative accountability. The project addresses the gap between expressive language understanding and deterministic governance compliance enforcement.

## 4. Architecture
- Neural extraction layer for procurement facts and route detection
- Symbolic policy engine and interaction logic
- Deterministic decision controller
- Auditor and append-only audit log storage
- Streamlit-based demonstration interface
- Benchmark evaluation framework with frozen benchmark artifacts

## 5. Key contributions
- Hybrid neuro-symbolic governance workflow
- Policy registry with deterministic symbolic reasoning
- Evidential decision logic and auditability
- Benchmark harness for route and final decision evaluation
- Reproducible research outputs and archival benchmark artifacts

## 6. Installation
1. Clone the repository.
2. Create and activate a virtual environment.
3. Install dependencies: `python -m pip install -r requirements.txt`
4. Ensure the project root is on `PYTHONPATH` when running local scripts if needed.

## 7. Running the demo
From the repository root:

`PYTHONPATH=. .venv/bin/python -m streamlit run app.py --server.headless true --server.port 8501`

## 8. Running tests
From the repository root:

`PYTHONPATH=. .venv/bin/python -m pytest -q`

## 9. Running benchmark
From the repository root:

`PYTHONPATH=. .venv/bin/python benchmark/run_project_evaluation.py`

## 10. Results
The repository contains benchmark evidence in `benchmark/results/` and reports in the evaluation output files. Current verified frozen benchmark results show:
- Neuro-Symbolic precision: 1.0000
- Neuro-Symbolic recall: 1.0000
- Neuro-Symbolic F1: 1.0000
- Neuro-Symbolic route accuracy: 0.6667
- Neuro-Symbolic decision accuracy: 0.4000

## 11. Baselines
- LLM-only
- RAG+LLM
- Symbolic-only
- Neuro-Symbolic

## 12. Error analysis
Review the generated benchmark outputs in `benchmark/results/error_analysis.md` and the evaluation report in `benchmark/results/evaluation_report.md` to understand remaining route- extraction and benchmark-semantic limitations.

## 13. Limitations
- The benchmark is frozen and must not be altered.
- Route extraction is still limited in some scenarios.
- Final decision accuracy remains bounded by the frozen benchmark semantics.
- The project is a research prototype rather than a universal production governance engine.

## 14. Future work
- Extend route extraction robustness
- Add richer evidence normalisation and conflict resolution
- Expand benchmark coverage and ablation studies
- Package the project for a reproducible public release

## 15. Citation section
Please add a publication citation once the project has a final accepted manuscript.

## 16. License
Add a repository license file before a public release. The repository currently does not include a license.
