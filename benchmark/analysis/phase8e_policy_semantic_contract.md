# Phase 8E-D: Policy Semantic Contract

**Date:** 2026-08-18  
**Version:** 1.0  
**Purpose:** Establish authoritative semantics for policy status determination  

---

## Core Principles

### 1. Separation of Concerns

Policy evaluation has TWO distinct phases:

**Phase A: Applicability (Trigger)**
- Determine if policy's trigger conditions apply to this procurement
- Trigger conditions define when the policy's subject matter is relevant
- Result: APPLICABLE or NOT_APPLICABLE (or UNKNOWN if insufficient facts)

**Phase B: Compliance (Enforcement)**
- Given the policy applies, determine if compliance requirements are met
- Enforcement conditions define what must be true for compliance
- Result: PASS, FAIL, or REVIEW_REQUIRED (or UNKNOWN if insufficient facts)

### 2. Policy Status Determination

The final policy status is derived from:

```
IF NOT_APPLICABLE → PASS (no compliance required)
IF UNKNOWN_APPLICABILITY → UNKNOWN (cannot determine if relevant)
IF APPLICABLE AND UNKNOWN_COMPLIANCE → REVIEW_REQUIRED (manual review needed)
IF APPLICABLE AND COMPLIANCE_MET → PASS (compliant)
IF APPLICABLE AND COMPLIANCE_NOT_MET → FAIL (non-compliant)
```

### 3. Missing Facts Semantics

**Missing Required Facts (for applicability):**
- These facts are needed to determine if policy applies
- Missing → trigger result cannot be determined → UNKNOWN status

**Missing Enforcement Facts (given applicability):**
- These facts are needed to verify compliance
- Missing → compliance state cannot be determined → REVIEW_REQUIRED status
- NOT downgraded to PASS (conservative governance)

### 4. Evidence Handling

**Missing Evidence (after applicability):**
- Even if trigger is TRUE, missing evidence for compliance → REVIEW_REQUIRED
- NOT downgraded to PASS without evidence

**Conflicting Evidence:**
- Conflicting claims about same requirement → REVIEW_REQUIRED
- Requires human adjudication

---

## Policy-Specific Contracts

### P001: GeM Mandatory (VIOLATION POLICY)

**Applicability:**
- Trigger: `gem_availability == true`
- If missing gem_availability fact → UNKNOWN
- If gem_availability == false → NOT_APPLICABLE (policy doesn't apply)
- If gem_availability == true → APPLICABLE

**Compliance (when applicable):**
- Requirement: procurement route must be "gem"
- If route == "gem" → PASS
- If route != "gem" → FAIL
- If route missing → REVIEW_REQUIRED

**Semantics:**
- VIOLATION policy: failure to use GeM when available is non-compliant
- Result: PASS (didn't violate) or FAIL (did violate)

---

### P002: Direct Procurement Without Quotation (COMPLIANCE POLICY)

**Applicability:**
- Trigger: `gem_not_available AND amount <= direct_purchase_limit`
- Missing facts: gem_availability, amount → UNKNOWN
- If both facts present and trigger is FALSE → NOT_APPLICABLE
- If both facts present and trigger is TRUE → APPLICABLE

**Compliance (when applicable):**
- Requirement: documented purchase order, fund availability
- Missing evidence → REVIEW_REQUIRED
- Present evidence → PASS (if valid) or FAIL (if invalid)

---

### P003: Purchase Committee (COMPLIANCE POLICY)

**Applicability:**
- Trigger: `amount > direct_purchase_limit AND amount <= purchase_committee_ceiling`
- Missing amount fact → UNKNOWN
- If trigger TRUE → APPLICABLE

**Enforcement (when applicable):**
- Requirement: `purchase_committee_formed == true AND purchase_committee_approval == true`
- Missing purchase_committee_formed → REVIEW_REQUIRED (cannot verify)
- Missing purchase_committee_approval → REVIEW_REQUIRED
- Both TRUE → PASS
- Either FALSE → FAIL

**Critical Rule:**
- If amount is in committee range but committee status is unknown → REVIEW_REQUIRED
- NOT → UNKNOWN (committee status is an enforcement detail, not applicability)

---

### P005-P010: Threshold-Based Policies

**Pattern:**
- Applicability: Amount-based or route-based triggers
- If missing amount and trigger depends on it → UNKNOWN
- If trigger TRUE but enforcement missing → REVIEW_REQUIRED
- If trigger FALSE → NOT_APPLICABLE (this value doesn't apply, not compliant/noncompliant)

---

## Reconciliation with Current Implementation

### Current Bugs (Hypotheses)

**Bug 1: UNKNOWN trigger = UNKNOWN status**
- Current: trigger_result == "UNKNOWN" → status = "UNKNOWN"
- Correct: Must distinguish between:
  - Applicability UNKNOWN (cannot determine if policy relevant)
  - Enforcement UNKNOWN (policy relevant but compliance state unknown)

**Bug 2: Missing facts after applicability = PASS**
- Current: If trigger false → return "PASS" immediately
- Correct: Must check if trigger false due to applicability vs. enforcement
  - If C1 (applicability) false → PASS (policy doesn't apply, no violation)
  - If C2+ (enforcement) unknown → REVIEW_REQUIRED (policy applies, compliance unknown)

**Bug 3: Implicit policies not evaluated**
- Current: Some policies aren't evaluated unless explicitly triggered
- Correct: All applicable policies should be evaluated deterministically

---

## Reference State Machines

### VIOLATION POLICY (e.g., P001)

```
START
├─ applicability determinable?
│  ├─ NO → UNKNOWN
│  └─ YES
│     ├─ triggered?
│     │  ├─ YES → FAIL (violation detected)
│     │  ├─ FALSE → PASS (no violation)
│     │  └─ UNKNOWN → UNKNOWN (cannot determine if violated)
│     └─ evidence missing?
│        └─ YES → REVIEW_REQUIRED (cannot fully verify)
```

### COMPLIANCE POLICY (e.g., P003)

```
START
├─ applicability determinable?
│  ├─ NO → UNKNOWN
│  └─ YES
│     ├─ applicable?
│     │  ├─ NO → PASS (policy doesn't apply)
│     │  └─ YES
│     │     ├─ enforcement determinable?
│     │     │  ├─ NO → REVIEW_REQUIRED (compliance uncertain)
│     │     │  └─ YES
│     │     │     ├─ compliant?
│     │     │     │  ├─ YES → PASS
│     │     │     │  └─ NO → FAIL
│     │     │     └─ evidence missing?
│     │     │        └─ YES → REVIEW_REQUIRED
│     │     └─ enforcement UNKNOWN?
│     │        └─ YES → REVIEW_REQUIRED (not UNKNOWN)
```

---

## Implementation Checklist

- [ ] Separate trigger (applicability) evaluation from enforcement
- [ ] Track which facts are applicability vs. enforcement
- [ ] Return REVIEW_REQUIRED for unknown enforcement (not UNKNOWN)
- [ ] Preserve NOT_APPLICABLE distinction (policy doesn't apply)
- [ ] Evaluate all applicable policies deterministically
- [ ] Validate evidence sufficiency separately
- [ ] Test state machine on reference scenarios

---

## Testing Strategy

1. **Unit tests for state machine transitions**
2. **Integration tests on representative failure scenarios**
3. **Regression tests on previously-passing scenarios**
4. **Comparative analysis: reference vs. current engine**

---

Generated: 2026-08-18  
Approved for implementation: PENDING
