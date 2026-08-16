# Benchmark Audit

## Scope and source authority

This benchmark was audited against the repository’s source-grounded procurement policy definitions and the authoritative procurement sources:

- GFR 2017, updated through 31.01.2026
- Manual for Procurement of Goods, Second Edition, 2024

The benchmark does not derive its gold labels by copying the current implementation’s predictions. Gold labels were assigned from the defined procurement logic and the corresponding rule provenance in the policy metadata, with each case carrying rule-level source references.

## Dataset summary

The benchmark contains 120 scenario inputs and 120 gold-label records.

- Dev: 51
- Validation: 39
- Test: 30

Final decision distribution across the benchmark:

- PROCEED: 57
- REJECT: 25
- CONDITIONALLY_ALLOWED: 13
- ESCALATE: 12
- INSUFFICIENT_EVIDENCE: 13

## Integrity checks

The following critical checks passed:

1. Input/gold alignment: 120 input files match 120 gold files.
2. No missing input or gold matches: no missing mappings, no orphan records.
3. Policy provenance completeness: every gold record carries the document name, rule section, and version.
4. Policy evaluation integrity: zero invalid policy references; all applicable policy IDs are limited to P001–P011.
5. Split integrity: the benchmark splits remained stable and consistent with the generated manifest.
6. Runtime smoke validation: project-venv runtime smoke checks reported successful execution with 120 records and the expected direct-purchase route behavior.

## Representative verified cases

The following benchmark entries were manually inspected and matched to source-grounded outcomes:

- S001 — GeM compliant direct purchase: PROCEED via Rule 149 / Procurement Manual §4.17.2
- S004 — Below direct-purchase boundary: PROCEED via Rule 154 / Procurement Manual §4.12
- S006 — Above threshold boundary: ESCALATE via Rule 154 / Procurement Manual §4.12
- S009 — Splitting / related procurement abuse: REJECT via Rule 157 / Rule 158
- S010 — Open tender with e-procurement evidence: PROCEED via Rule 161 / Rule 159 / Rule 160
- S012 — Single tender / proprietary item with PAC justification: CONDITIONALLY_ALLOWED via Rule 166 / Procurement Manual §4.1
- S013 — Missing e-publishing proof: INSUFFICIENT_EVIDENCE via Rule 159
- S014 — Conflicting GeM evidence: ESCALATE via Rule 149 / Procurement Manual §4.17.2
- S016 — Adversarial split procurement: REJECT via Rule 157 / Rule 161

These examples confirm that the gold labels encode the intended procurement logic rather than the current model’s predictions.

## Category and rule coverage

The benchmark spans the required policy families:

- GeM compliance and exceptions
- Direct purchase thresholds and border cases
- Purchase committee approvals
- Splitting and related-procurement controls
- Open tender and e-procurement requirements
- Limited tender and single-source exceptions
- Conflicting evidence and insufficient evidence handling

This coverage prevents the dataset from being skewed toward a single route or policy class.

## Final assessment

Status: BENCHMARK_READY

The benchmark passes the critical scientific and structural checks required before evaluation claims: it has matching inputs and gold records, complete provenance, no invalid policy references, valid split counts, and independent source-grounding. The dataset is therefore suitable for evaluation work under the current procurement policy specification.

The audit artifact is stored at [benchmark/results/benchmark_source_audit.json](../benchmark/results/benchmark_source_audit.json).
