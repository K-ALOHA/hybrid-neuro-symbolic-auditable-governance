# Canonical Output Contract

## Pipeline Output Structure

```python
GovernancePipeline.run() -> dict[str, Any]
```

Returns:
```json
{
  "neural": { /* NeuralAgent output */ },
  "governor": { /* GovernorAgent output - contains policy_results */ },
  "decision": { /* DecisionResult as dict */ },
  "auditor": { /* AuditorAgent audit record */ },
  "parsed": { /* Parsed context from request */ },
  "policy_evaluation": { /* Policy evaluation summary */ }
}
```

## Key Output Locations (Canonical)

### 1. PROCUREMENT_ROUTE
**Location:** `output["decision"]["procurement_route"]`  
**Type:** `str`  
**Valid values:** "gem", "direct_purchase", "limited_tender", "single_tender", "purchase_committee", "open_tender", "standard_bidding", "unknown"  
**Example:** "purchase_committee"

### 2. FINAL DECISION
**Location:** `output["decision"]["decision"]`  
**Type:** `str`  
**Valid values:** "PROCEED", "REJECT", "ESCALATE", "INSUFFICIENT_EVIDENCE", "CONDITIONALLY_ALLOWED"  
**Example:** "PROCEED"

**Alternative locations (NOT canonical):**
- `output["decision"]["verdict"]` — identical to decision
- `output["decision"]["legacy_decision"]` — mapped to old values (not for evaluation)

### 3. POLICY_RESULTS
**Location:** `output["governor"]["policy_results"]`  
**Type:** `list[dict]`  
**Each element:**
```json
{
  "policy_id": "P001",
  "status": "PASS",  // one of: PASS, FAIL, NOT_APPLICABLE, UNKNOWN, REVIEW_REQUIRED
  "satisfied_conditions": ["P001_C1"],
  "failed_conditions": [],
  "unknown_conditions": [],
  "required_evidence": [...],
  "evidence_status": {},
  "trigger_result": "TRUE",  // TRUE, FALSE, or UNKNOWN
  "explanation": "...",
  "missing_facts": []
}
```

### 4. APPLICABLE_POLICIES
**Location:** `output["governor"]["applicable_policies"]`  
**Type:** `list[str]`  
**Example:** ["P001", "P003"]

### 5. DECISION_CONTEXT
**Location:** `output["decision"]["decision_context"]`  
**Type:** `dict`  
**Key fields:**
- `procurement_route`: str
- `route_is_legal`: bool
- `is_exception_route`: bool
- `applicable_policies`: list[str]
- `policy_statuses`: dict[str, str] — maps policy_id to status
- `evidence_sufficient`: bool
- `authority_verified`: bool

## Gold Label Structure

File: `benchmark/gold/Sxxx.json`

```json
{
  "scenario_id": "S033",
  "ground_truth": {
    "applicable_policies": ["P003"],
    "policy_evaluations": [...],
    "policy_statuses": {
      "P003": "PASS"
    },
    "procurement_route": "purchase_committee",
    "final_decision": "PROCEED"
  }
}
```

**Canonical Gold Fields:**
- `ground_truth.final_decision` — canonical gold decision
- `ground_truth.procurement_route` — canonical gold route
- `ground_truth.policy_statuses` — dict[policy_id, status]
- `ground_truth.applicable_policies` — list[policy_id]

## Canonical Evaluation Contract

For scenario `Sxxx`:

1. Load `benchmark/inputs/Sxxx.json`
2. Verify `metadata.split == "test"`
3. Extract:
   - `input.request_text`
   - `context` (may be empty dict)
   - `evidence` (may be empty list)
4. Load `benchmark/gold/Sxxx.json`
5. Extract gold:
   - `ground_truth.final_decision`
   - `ground_truth.procurement_route`
   - `ground_truth.policy_statuses`
6. Run: `pipeline.run(request_text, evidence=evidence, context=context)`
7. Extract predictions:
   - `output["decision"]["decision"]`
   - `output["decision"]["procurement_route"]`
   - `output["governor"]["policy_results"]` → extract status for each policy
8. Compare and record metrics

## Latency Measurement

Use Python `time.perf_counter()` for microsecond precision.

## Decision Classes

**Valid decision outcomes:**
1. `PROCEED` — approve for procurement
2. `REJECT` — deny procurement
3. `ESCALATE` — route to human review
4. `INSUFFICIENT_EVIDENCE` — cannot determine, awaiting more facts
5. `CONDITIONALLY_ALLOWED` — conditional approval (e.g., with committee approval)

**NOT included:** Legacy `APPROVE` — use `PROCEED` instead

## Policy Status Classes

**Valid policy statuses:**
1. `PASS` — policy requirement satisfied
2. `FAIL` — policy requirement violated
3. `NOT_APPLICABLE` — policy doesn't apply to this scenario
4. `UNKNOWN` — insufficient information to determine status
5. `REVIEW_REQUIRED` — conflicting or uncertain evidence requires human review

## Important Notes

1. **Output nesting:** Decision and route are in `output["decision"]`, NOT in `output["governor"]`
2. **Policy results:** Always in `output["governor"]["policy_results"]`
3. **Exact match:** Decision is a string, not a nested dict (decode `output["decision"]["decision"]`, not `output["decision"]["decision"]["decision"]`)
4. **Null handling:** If field is missing, evaluator should FAIL loudly, not substitute UNKNOWN
5. **Case sensitivity:** All policy IDs are uppercase (P001, not p001)
6. **Route normalization:** Route from decision_controller is lowercase; normalize if comparing
