# System Architecture - Hybrid Neuro-Symbolic Governance Framework

## Overview

This document describes the actual implemented architecture of the hybrid neuro-symbolic framework. It documents only components and behaviors that exist in Phase 8D baseline code.

## High-Level Data Flow

```
Request (text + optional context)
    ↓
[Neural Agent] → Extraction → Structured Facts
    ↓
[Policy Engine] → Evaluation → Policy Statuses
    ↓
[Decision Controller] → Synthesis → Final Decision
    ↓
[Auditor] → Tracing & Recording
    ↓
Output (Decision + Audit Trail)
```

## Component Architecture

### 1. Neural Agent (`neural_agent.py`)

**Purpose**: Extract structured procurement facts from unstructured request text.

**Interface**:
```python
def extract_procurement_facts(text: str, context: dict) -> dict
```

**Inputs**:
- `text`: Natural language procurement request
- `context`: Optional structured context (amount, department, etc.)

**Process**:
1. Parse text for explicit procurement details (amount, vendor, department)
2. Apply domain-specific stopwords and cleaning
3. Extract implicit facts (entity type, procurement category)
4. Merge extracted facts with provided context
5. Return structured fact dictionary

**Output**: Dictionary of extracted facts
```python
{
    "amount": {"value": 100000, "confidence": 0.9},
    "vendor": {"value": "Vendor X", "confidence": 0.8},
    "procurement_type": {"value": "goods", "confidence": 0.95},
    "department": {"value": "ICT", "confidence": 0.9},
    "entity": {"value": "central_government", "confidence": 0.85},
    ...other extracted facts...
}
```

**Key Design Decisions**:
- Confidence scores indicate extraction reliability
- Conservative: marks uncertain extractions explicitly
- Merges context with neural extraction (context overrides ambiguous text extraction)
- Uses spaCy for NER where available

### 2. Policy Engine (`policy/engine/policy_engine.py`)

**Purpose**: Deterministic rule-based evaluation of procurement policies.

**Architecture**:

#### 2.1 PolicyEngine Class

```python
class PolicyEngine:
    def __init__(self):
        self.thresholds = {
            "direct_purchase_limit": {"value": 25000},
            "purchase_committee_ceiling": {"value": 250000},
            "e_publish_threshold": {"value": 2500000},
            ...
        }
        self.policies = {...}  # Policy definitions
```

#### 2.2 Policy Evaluation Flow

**High-level evaluation**:
```python
result = engine.evaluate_one(policy_id, facts, evidence, domain)
```

**Returns**:
```python
{
    "policy_id": "P001",
    "trigger_result": "TRUE",  # Does the policy apply?
    "status": "PASS",           # PASS | FAIL | UNKNOWN | REVIEW_REQUIRED
    "conditions": [...],        # Individual condition results
    "reason": "explanation"
}
```

#### 2.3 Core Policies (P001–P011)

| Policy | Rule | Applicability |
|--------|------|---------------|
| P001 | GeM gate: if available and no exception, use GeM | GeM route only |
| P002 | Direct purchase without quotation | amount ≤ 25K, direct_purchase route |
| P003 | Purchase committee approval | 25K < amount ≤ 250K, purchase_committee route |
| P005 | Standard bidding thresholds | standard_bidding route |
| P006 | Open tender mode requirements | open_tender route |
| P007 | Limited tender mode requirements | limited_tender route |
| P008 | Single tender mode requirements | single_tender route |
| P009 | E-publication requirement | large amount threshold |
| P010 | Bidder adequacy | competitive routes |
| P011 | Registry evidence when GeM available | outside-GeM routes with GeM available |

#### 2.4 Policy Scoping

**Scope determination** via `_scoped_policy_ids()`:
```python
def _scoped_policy_ids(facts):
    """Return policies applicable to given facts."""
    route = facts.get("procurement_route")
    
    # Route-based scoping: only policies for this route
    if route == "direct_purchase":
        return ["P002"]
    elif route == "purchase_committee":
        return ["P003"]
    elif route == "open_tender":
        return ["P006", "P009", "P010"]
    # ... etc
```

**Key principle**: Only evaluate policies applicable to the selected route. This prevents spurious failures from irrelevant policies.

### 3. Interaction Engine (`policy/engine/interaction_engine.py`)

**Purpose**: Orchestrate policy application and route gating.

**Key Methods**:

#### 3.1 Route Selection
```python
def _select_procurement_route(facts: dict) -> str
```

**Logic**:
1. Check GeM availability → if available and no exception, route to "gem"
2. Check amount thresholds:
   - ≤ 25K → "direct_purchase"
   - 25K–250K → "purchase_committee"
   - > 250K → "standard_bidding" (or specific tender mode if specified)

#### 3.2 Policy Gating

```python
def _apply_p001_gate(facts, results):
    """Gate GeM-mandated routes."""
    if gem_available and not gem_exception:
        # Enforce GeM route, deactivate non-GeM policies
        return filtered_results
```

Ensures GeM precedence while allowing route specification to override.

#### 3.3 Evaluation

```python
def evaluate(facts, evidence, domain):
    """Evaluate all policies for given facts."""
    route = _select_procurement_route(facts)
    scoped_policies = _scoped_policy_ids(facts)
    
    results = []
    for policy_id in scoped_policies:
        result = engine.evaluate_one(policy_id, facts, evidence, domain)
        results.append(result)
    
    return {
        "procurement_route": route,
        "policy_evaluations": results,
        "facts_used": facts
    }
```

### 4. Decision Controller (`decision_controller.py`)

**Purpose**: Synthesize policy evaluations into a final governance decision.

**Decision Logic**:
```python
def decide(policy_evaluations, route, facts):
    """Synthesize decision from policy results."""
    
    has_fail = any(r["status"] == "FAIL" for r in policy_evaluations)
    has_unknown = any(r["status"] == "UNKNOWN" for r in policy_evaluations)
    has_pass = any(r["status"] == "PASS" for r in policy_evaluations)
    
    # Conservative: prefer REVIEW_REQUIRED over forced predictions
    if has_unknown:
        return "REVIEW_REQUIRED"
    
    if has_fail:
        return "REJECT"
    
    if all(r["status"] == "PASS" for r in policy_evaluations):
        return "PROCEED"
    
    # Conflicting statuses
    return "ESCALATE"
```

**Decision States**:
- `PROCEED`: All policies pass; decision is authorized
- `REJECT`: Any policy fails; decision is denied
- `REVIEW_REQUIRED`: Uncertain; human review needed
- `ESCALATE`: Conflict or exceptional case
- `INSUFFICIENT_EVIDENCE`: Cannot evaluate
- `CONDITIONALLY_ALLOWED`: Permitted with conditions

**Key Principle**: Conservative—when uncertain, returns `REVIEW_REQUIRED` rather than forcing a proceed/reject.

### 5. Auditor (`auditor_agent.py`)

**Purpose**: Record and trace every decision for auditability.

**Audit Record**:
```python
{
    "scenario_id": "S024",
    "timestamp": "2026-08-18T12:34:56Z",
    "request_text": "...",
    "extracted_facts": {...},
    "policy_evaluations": [...],
    "procurement_route": "open_tender",
    "final_decision": "PROCEED",
    "decision_rationale": "All applicable policies pass",
    "audit_trail": [
        {"stage": "extraction", "details": {...}},
        {"stage": "policy_evaluation", "details": {...}},
        {"stage": "decision_synthesis", "details": {...}}
    ]
}
```

**Storage**: `audit/audit_records.jsonl` (append-only)

**Traceability**: Every decision links back to:
- Extracted facts used
- Policy evaluations performed
- Individual policy conditions
- Final decision rationale

### 6. Governance Pipeline (`pipeline.py`)

**Purpose**: Orchestrate the complete workflow.

**Class**: `GovernancePipeline`

**Main Method**:
```python
def run(request_text: str, context: dict = None) -> dict
```

**Execution Steps**:
1. **Neural extraction**: Pass text to neural agent
2. **Policy evaluation**: Pass facts to policy engine
3. **Decision synthesis**: Pass evaluations to decision controller
4. **Auditing**: Record complete trace with auditor
5. **Return**: Final decision + audit trail

**Output Structure**:
```python
{
    "decision": {
        "final_decision": "PROCEED",
        "route": "open_tender",
        "policy_evaluations": [...]
    },
    "neural": {
        "extraction": {...},
        "confidence": {...}
    },
    "audit_trail": [...]
}
```

## Data Flow Details

### Fact Extraction → Policy Evaluation

**Critical interface**: The `facts` dictionary passed to PolicyEngine must contain all facts referenced by policy conditions.

**Key facts**:
- `amount`: Procurement value (numeric)
- `procurement_route`: Selected route (string)
- `gem_availability`: Is item on GeM? (boolean)
- `entity`: Government entity type (string)
- `procurement_type`: goods, services, works (string)
- `tender_mode`: open, limited, single (string, if applicable)
- Policy-specific conditions (e.g., `purchase_committee_formed`)

**Problem identified in Phase 8**: Neural extraction does not reliably produce all required facts. This causes cascading failures downstream.

### Policy Evaluation → Decision

**Trace**: Each policy evaluation includes:
- Policy ID and description
- Trigger result (does policy apply?)
- Status (PASS/FAIL/UNKNOWN/REVIEW_REQUIRED)
- Individual condition results
- Evidence used

**Decision synthesis** aggregates these results:
- All pass → PROCEED
- Any fail → REJECT
- Any unknown → REVIEW_REQUIRED
- Conflicting → ESCALATE

## Key Design Principles

### 1. Conservative Uncertainty

The system prefers explicit uncertainty (`UNKNOWN`, `REVIEW_REQUIRED`) over false confidence. This reflects the principle that **honest uncertainty is better than wrong confidence** in governance decisions.

**Implementation**:
- Policies return `UNKNOWN` when insufficient evidence
- Decision controller defaults to `REVIEW_REQUIRED` when uncertain
- Audit trail explicitly documents what is certain vs. uncertain

### 2. Deterministic Governance

Once facts are extracted, all subsequent evaluations are deterministic:
- Same facts → same policy evaluations → same decision
- No randomness in governance logic
- Reproducible and auditable

### 3. Scope-Based Policy Selection

Policies are evaluated only for applicable routes:
- Direct purchase policies only evaluated for direct_purchase route
- Tender policies only evaluated for tender routes
- Prevents spurious policy failures

### 4. Explicit Auditability

Every stage is recorded:
- What facts were extracted and from where
- Which policies were evaluated
- What evidence was used
- Why each policy passed/failed
- How the final decision was synthesized

**Enable verification**: Humans can review the complete trace and verify the decision is correct.

## Limitations in Current Implementation

### 1. Fact Extraction Quality

Phase 8 analysis found that 66.1% of failures are due to `INPUT_INSUFFICIENT`—missing or misextracted facts. The neural agent cannot reliably extract all required facts.

### 2. Policy Scope Definition

Policy applicability depends on route selection, which depends on extracted facts. If route extraction is wrong, policy scope is wrong.

### 3. Ground Truth Uncertainty

The benchmark's 17.81% decision accuracy is likely due to a combination of:
- Extraction gaps (66.1% per Phase 8H analysis)
- Policy semantics misalignment (127 policy mismatches per Phase 8E)
- Route selection uncertainty

### 4. No Probabilistic Reasoning

The system uses binary (PASS/FAIL) or ternary (PASS/FAIL/UNKNOWN) logic. It does not use confidence scores to propagate uncertainty through the policy evaluation pipeline.

## Testing & Validation

### Baseline Tests

**File**: `tests/test_procurement_governance.py` (59 tests)

Tests core policy logic:
- Policy evaluation correctness
- Route selection accuracy
- Decision synthesis logic
- Audit trail recording

**Status**: All 59 tests pass ✓

### Phase 8 Analysis Tests

**Files**: 
- `tests/test_policy_scope_phase4.py` (policy scoping tests)
- `tests/test_phase8_p007_fix.py` (P007 compliance tests)
- `tests/test_phase8j_tender_mode_derivation.py` (rejected tender_mode patch)
- Others

**Status**: 21 pre-existing failures across Phase 8 test files

These represent gaps between attempted improvements and the frozen Phase 8D baseline.

## Performance Characteristics

### Latency
- Neural extraction: ~200–500ms (depends on LLM)
- Policy evaluation: ~10–50ms
- Decision synthesis: <1ms
- Audit recording: <1ms
- **Total**: ~200–550ms per request

### Scalability
- Policy engine: O(n) in number of applicable policies (typically 1–7)
- Decision controller: O(n) in number of policy evaluations
- Auditor: O(1) append
- **No known scaling bottlenecks for typical governance load**

## Configuration & Customization

### Policy Thresholds

Edit in `policy/engine/policy_engine.py`:
```python
self.thresholds = {
    "direct_purchase_limit": {"value": 25000},
    "purchase_committee_ceiling": {"value": 250000},
    # Adjust as needed
}
```

### Policy Definitions

Policies are defined in `policy/engine/policy_engine.py` with conditions that reference facts.

### Route Selection Logic

Modify `_select_procurement_route()` in `policy/engine/interaction_engine.py`.

## Conclusion

The architecture successfully demonstrates hybrid neuro-symbolic governance by:
1. **Separating concerns**: Extraction, evaluation, decision, audit
2. **Preserving auditability**: Complete trace of all decisions
3. **Implementing conservatism**: Explicit handling of uncertainty
4. **Enabling verification**: Humans can review every step

The main architectural challenge is **extraction quality**—the system is only as good as the facts fed to the policy engine. This is documented as a key finding in Phase 8 analysis.
