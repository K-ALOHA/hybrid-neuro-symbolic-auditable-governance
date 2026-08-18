# Phase 8E-B: Policy Registry Contract Audit

## Overview

This audit documents the semantic contract for each policy, including:
- Trigger conditions (applicability)
- Compliance requirements (enforcement)
- Required evidence
- Semantic polarity (violation vs. compliance)

## Key Questions

1. **Can applicability be determined deterministically?**
   - Does the engine have all required facts to evaluate trigger conditions?
   - Which missing facts block applicability determination?

2. **Can compliance be determined separately from applicability?**
   - Once applicable, are enforcement conditions clear?
   - What causes UNKNOWN vs. REVIEW_REQUIRED?

3. **What causes policy status errors?**
   - Are conditions evaluated correctly?
   - Is evidence handling correct?
   - Are thresholds correct?

---

## Per-Policy Contract

### P001: GeM Mandatory Procurement

**Source:** GFR_2017 Rule 149 / Procurement Manual §4.17.2

**Applicability:**
- Entity types: central_government, autonomous_bodies, PSU
- Procurement types: goods, services
- Notes: Applies where item/service is available on GeM portal as common use item.

**Required Facts (for applicability):**
```
[
  "procurement_item",
  "amount",
  "gem_availability",
  "entity"
]
```

**Trigger Conditions:**

- **P001_C1:** `gem_availability == true`
  - Procured item or service is available on GeM.

- **P001_C2:** `procurement_route != 'gem'`
  - Procurement is not being routed through GeM.

**Compliance Semantics:**
- Compliant action: Route procurement through GeM portal.
- Violation action: Outside-GeM procurement without valid exception is non-compliant.
- Missing info action: Obtain GeM availability status before routing decision.
- Authority: Competent Financial Authority

**Required Evidence:**
- gem_catalogue_availability_confirmation

**Related Policies:**
- P011

**Precedence Notes:**
P001 determines whether outside-GeM rules (P002–P011) may apply. If GeM available and no valid exception, outside-GeM routes are blocked.

**Exceptions:**

- **P001_E1:** Item not available on GeM despite being common use category — requires documented justification per Manual.
  - Evidence: gem_unavailability_certificate, competent_authority_approval

---

### P002: Direct Procurement Without Quotation

**Source:** GFR_2017 Rule 154 / Procurement Manual §4.12

**Applicability:**
- Entity types: central_government
- Procurement types: goods
- Notes: Applies to direct purchase without quotation when GeM not applicable or exempted.

**Required Facts (for applicability):**
```
[
  "amount",
  "gem_availability",
  "procurement_route"
]
```

**Trigger Conditions:**

- **P002_C1:** `gem_availability == false OR gem_exception_valid == true`
  - GeM not applicable or valid outside-GeM exception exists.

- **P002_C2:** `amount <= direct_purchase_limit`
  - Estimated value within direct purchase without quotation limit per Rule 154.

**Compliance Semantics:**
- Compliant action: Direct purchase without quotation within prescribed limit.
- Violation action: Direct purchase exceeding limit or without authority — non-compliant.
- Missing info action: Provide estimated amount and GeM applicability status.
- Authority: Purchase Officer / Competent Authority per Rule 154

**Required Evidence:**
- purchase_requisition, fund_availability_certificate

**Related Policies:**
- P001, P003, P005

**Precedence Notes:**
Depends on P001 GeM status. If amount exceeds direct limit, P003 or P005/P006–P008 apply.

**Exceptions:**
- None

---

### P003: Purchase Committee

**Source:** GFR_2017 Rule 155 / Procurement Manual §4.13

**Applicability:**
- Entity types: central_government
- Procurement types: goods
- Notes: Purchase Committee constitution and approval for purchases above direct purchase limit.

**Required Facts (for applicability):**
```
[
  "amount",
  "purchase_committee_formed",
  "purchase_committee_approval"
]
```

**Trigger Conditions:**

- **P003_C1:** `amount > direct_purchase_limit AND amount <= purchase_committee_ceiling`
  - Value exceeds direct purchase limit and falls within Purchase Committee range.

- **P003_C2:** `purchase_committee_formed == true AND purchase_committee_approval == true`
  - Purchase Committee duly constituted and has approved procurement.

**Compliance Semantics:**
- Compliant action: Procure through Purchase Committee with documented minutes.
- Violation action: Procurement without Purchase Committee where required.
- Missing info action: Confirm amount band and Purchase Committee status.
- Authority: Purchase Committee as per Rule 155

**Required Evidence:**
- purchase_committee_minutes, committee_constitution_order

**Related Policies:**
- P001, P002, P005

**Precedence Notes:**
Depends on GeM status (P001) and value thresholds relative to P002.

**Exceptions:**
- None

---

### P004: Prohibition of Demand Splitting

**Source:** GFR_2017 Rule 157

**Applicability:**
- Entity types: central_government
- Procurement types: goods, services, works
- Notes: Prohibits splitting procurement to avoid higher-level approval or tender requirements.

**Required Facts (for applicability):**
```
[
  "amount",
  "related_procurement",
  "procurement_history",
  "procurement_item"
]
```

**Trigger Conditions:**

- **P004_C1:** `related_procurement_present == true`
  - Related or contemporaneous procurement exists for same/similar requirement.

- **P004_C2:** `effective_combined_value > amount`
  - Combined value of split procurements exceeds individual request amount.

- **P004_C3:** `splitting_intent_indicator == true`
  - Evidence suggests deliberate splitting to circumvent thresholds.

**Compliance Semantics:**
- Compliant action: Aggregate related procurements and apply correct route/threshold.
- Violation action: Treat as single procurement at combined value; reject split routing.
- Missing info action: Provide related procurement history and requisition cross-references.
- Authority: Competent Financial Authority

**Required Evidence:**
- procurement_history_records, related_requisition_references

**Related Policies:**
- P002, P003, P005, P006, P007, P008

**Precedence Notes:**
Can alter effective procurement context/value affecting P002–P008 applicability.

**Exceptions:**

- **P004_E1:** Genuine separate requirements with documented independent need.
  - Evidence: independent_requirement_justification

---

### P005: Standard Bidding

**Source:** GFR_2017 Rule 158

**Applicability:**
- Entity types: central_government
- Procurement types: goods, services, works
- Notes: Default competitive bidding when P002/P003 routes do not apply.

**Required Facts (for applicability):**
```
[
  "amount",
  "procurement_route"
]
```

**Trigger Conditions:**

- **P005_C1:** `amount > purchase_committee_ceiling OR NOT covered_by(P002,P003)`
  - Value exceeds Purchase Committee ceiling or not covered by direct/PC routes.

**Compliance Semantics:**
- Compliant action: Conduct standard bidding process per Rule 158.
- Violation action: Non-competitive procurement without valid exception.
- Missing info action: Confirm value band and whether lower routes (P002/P003) apply.
- Authority: Competent Financial Authority per Rule 158

**Required Evidence:**
- bid_document, technical_specifications, financial_approval

**Related Policies:**
- P002, P003, P006, P007, P008, P009, P010

**Precedence Notes:**
Applies when P002/P003 do not cover procurement; triggers tender mode selection P006–P008.

**Exceptions:**
- None

---

### P006: Open Tender Enquiry

**Source:** GFR_2017 Rule 161 / Procurement Manual §4.2

**Applicability:**
- Entity types: central_government
- Procurement types: goods, services, works
- Notes: Open tender for high-value procurements per Rule 161.

**Required Facts (for applicability):**
```
[
  "amount",
  "tender_mode",
  "bidder_count"
]
```

**Trigger Conditions:**

- **P006_C1:** `amount >= open_tender_threshold`
  - Estimated value meets or exceeds open tender threshold.

- **P006_C2:** `tender_mode == 'open'`
  - Open tender enquiry selected as bidding mode.

**Compliance Semantics:**
- Compliant action: Conduct open tender enquiry with wide publication.
- Violation action: Using restricted mode without authority where open tender required.
- Missing info action: Provide estimated value and intended tender mode.
- Authority: Tender Inviting Authority

**Required Evidence:**
- nit_document, e_publish_proof, bid_submission_records

**Related Policies:**
- P005, P007, P008, P009, P010

**Precedence Notes:**
Selected when value exceeds open tender threshold; P009/P010 procedural requirements apply.

**Exceptions:**
- None

---

### P007: Limited Tender Enquiry

**Source:** GFR_2017 Rule 162 / Procurement Manual §4.1

**Applicability:**
- Entity types: central_government
- Procurement types: goods, services
- Notes: Limited tender enquiry for mid-value procurements.

**Required Facts (for applicability):**
```
[
  "amount",
  "tender_mode",
  "bidder_count"
]
```

**Trigger Conditions:**

- **P007_C1:** `amount >= limited_tender_min AND amount < open_tender_threshold`
  - Value within limited tender enquiry band.

- **P007_C2:** `tender_mode == 'limited'`
  - Limited tender enquiry selected.

- **P007_C3:** `bidder_count >= minimum_lte_bidders`
  - Minimum number of bidders invited per Rule 162.

**Compliance Semantics:**
- Compliant action: Invite minimum prescribed bidders for limited tender.
- Violation action: Insufficient bidders or wrong tender mode for value band.
- Missing info action: Provide amount, tender mode, and bidder count.
- Authority: Purchase Officer / Competent Authority

**Required Evidence:**
- bidder_list, quotation_invitations, comparative_statement

**Related Policies:**
- P005, P006, P008

**Precedence Notes:**
Mutually exclusive with P006/P008 for same value band unless exception applies.

**Exceptions:**
- None

---

### P008: Single Tender / PAC

**Source:** GFR_2017 Rule 166 / Procurement Manual §4.1

**Applicability:**
- Entity types: central_government
- Procurement types: goods, services
- Notes: Single tender enquiry or Purchase Approval Committee for proprietary/exceptional cases.

**Required Facts (for applicability):**
```
[
  "amount",
  "tender_mode",
  "proprietary_status",
  "single_source_justification"
]
```

**Trigger Conditions:**

- **P008_C1:** `tender_mode == 'single' OR proprietary_status == true`
  - Single tender or proprietary procurement indicated.

- **P008_C2:** `single_source_justification == true`
  - Valid single-source justification documented.

**Compliance Semantics:**
- Compliant action: Single tender with PAC approval and documented sole-source justification.
- Violation action: Single tender without valid justification or PAC approval.
- Missing info action: Provide proprietary status, justification, and PAC approval evidence.
- Authority: Purchase Approval Committee / Competent Authority per Rule 166

**Required Evidence:**
- single_source_justification_document, pac_approval, technical_sole_source_certificate

**Related Policies:**
- P005, P006, P007

**Precedence Notes:**
Exception route; requires documented justification overriding competitive bidding.

**Exceptions:**

- **P008_E1:** Emergency procurement per GFR emergency provisions.
  - Evidence: emergency_declaration, competent_authority_approval

---

### P009: E-Publishing

**Source:** GFR_2017 Rule 159

**Applicability:**
- Entity types: central_government
- Procurement types: goods, services, works
- Notes: Mandatory e-publishing of tender notices above prescribed threshold.

**Required Facts (for applicability):**
```
[
  "amount",
  "e_publish_done",
  "tender_mode"
]
```

**Trigger Conditions:**

- **P009_C1:** `amount >= e_publish_threshold`
  - Value meets e-publishing threshold per Rule 159.

- **P009_C2:** `e_publish_done == true`
  - Tender notice e-published on CPPP/e-procurement portal.

**Compliance Semantics:**
- Compliant action: E-publish tender notice before bid opening.
- Violation action: Tender not e-published where mandatory.
- Missing info action: Confirm value and e-publication status.
- Authority: Tender Inviting Authority

**Required Evidence:**
- e_publish_certificate, cppp_publication_reference

**Related Policies:**
- P005, P006, P010

**Precedence Notes:**
Procedural requirement overlay on P005–P008 tender processes.

**Exceptions:**

- **P009_E1:** Emergency procurement exempt from e-publishing timeline.
  - Evidence: emergency_declaration

---

### P010: E-Procurement

**Source:** GFR_2017 Rule 160 / Procurement Manual §1.10.2

**Applicability:**
- Entity types: central_government
- Procurement types: goods, services, works
- Notes: Mandatory e-procurement for tenders above prescribed threshold.

**Required Facts (for applicability):**
```
[
  "amount",
  "e_procurement_used",
  "tender_mode"
]
```

**Trigger Conditions:**

- **P010_C1:** `amount >= e_procurement_threshold`
  - Value meets mandatory e-procurement threshold.

- **P010_C2:** `e_procurement_used == true`
  - Procurement conducted through approved e-procurement platform.

**Compliance Semantics:**
- Compliant action: Conduct tender through NIC/e-procurement portal.
- Violation action: Manual tender process where e-procurement mandatory.
- Missing info action: Confirm value and e-procurement platform usage.
- Authority: Tender Inviting Authority

**Required Evidence:**
- e_procurement_platform_receipt, bid_opening_record

**Related Policies:**
- P005, P006, P009

**Precedence Notes:**
Procedural overlay; applies alongside tender mode policies.

**Exceptions:**

- **P010_E1:** Exemption per Rule 160 proviso or Manual §1.10.2.
  - Evidence: e_procurement_exemption_order

---

### P011: Outside-GeM Evidence Requirement

**Source:** PROC_MANUAL_2024 GeMAR&PTS provisions / Manual §4.17

**Applicability:**
- Entity types: central_government
- Procurement types: goods, services
- Notes: Evidence requirements for procurement outside GeM when item available on GeM.

**Required Facts (for applicability):**
```
[
  "gem_availability",
  "gem_exception_valid",
  "outside_gem_evidence"
]
```

**Trigger Conditions:**

- **P011_C1:** `gem_availability == true`
  - Item available on GeM but outside-GeM route proposed.

- **P011_C2:** `outside_gem_evidence == true`
  - GeMAR&PTS or equivalent outside-GeM evidence provided.

**Compliance Semantics:**
- Compliant action: Obtain GeMAR&PTS approval before outside-GeM procurement.
- Violation action: Outside-GeM procurement without GeMAR&PTS evidence.
- Missing info action: Provide GeMAR&PTS certificate or valid GeM unavailability proof.
- Authority: Competent Financial Authority

**Required Evidence:**
- gemar_pts_certificate, competent_authority_approval, gem_unavailability_or_exception_proof

**Related Policies:**
- P001

**Precedence Notes:**
Subordinate to P001; provides evidence gate for outside-GeM procurement.

**Exceptions:**
- None

---

## Critical Semantic Analysis

### P001: GeM Mandatory
- **Applicability:** Deterministic - requires `gem_availability` fact
- **Semantics:** VIOLATION policy - missing GeM means non-compliant
- **Expected behavior:** 
  - If gem_availability=true → violation detected → FAIL
  - If gem_availability=false → no violation → PASS
  - If gem_availability=UNKNOWN → cannot determine applicability → UNKNOWN

### P003: Purchase Committee
- **Applicability:** Depends on amount thresholds
  - `amount > direct_purchase_limit AND amount <= purchase_committee_ceiling`
- **Enforcement:** Depends on committee status
  - `purchase_committee_formed == true AND purchase_committee_approval == true`
- **Critical question:** What if amount is unknown? What if committee status is unknown?
  - Missing amount → cannot determine applicability → UNKNOWN
  - Applicability TRUE but missing committee → REVIEW_REQUIRED (compliance needed)
  - Applicability TRUE but committee_approval=false → FAIL (mandatory approval missing)

### P007: Limited Tender
- **Applicability:** Value threshold-dependent AND exception must be valid
- **Trigger:** exception_valid_tender AND num_bidders >= 3 AND date_published
- **Issue:** Missing `exception_valid_tender` → UNKNOWN applicability

### P009: E-Publishing
- **Applicability:** Amount > e-pub_threshold AND tenure_type not exempted
- **Enforcement:** `e_publish_done == true`
- **Issue:** Missing `e_publish_done` → REVIEW_REQUIRED (compliance needed)

### P010: E-Procurement
- **Similar to P009:** Threshold-based applicability + enforcement requirement

## Semantic Contract Hypotheses

### Hypothesis 1: Applicability vs. Compliance Confusion

**Problem:** System may be treating applicability check failure (trigger=FALSE) as compliance pass.

**Example - P003:**
- Gold: purchase_committee=TRUE, approval=TRUE → PASS
- Engine: If amount is unknown → applicability can't be determined → UNKNOWN
- Bug: Engine might return PASS when it should return UNKNOWN

**Root Cause:** The _derive_status() function may conflate:
- "Trigger is FALSE because conditions are not met" (policy doesn't apply)
- "Trigger is FALSE because enforcement conditions are not satisfied" (policy applies but violated)

### Hypothesis 2: Missing Facts Handling

**Problem:** System may be treating missing MANDATORY facts as FALSE rather than UNKNOWN.

**Example:** If purchase_committee_formed is null/missing:
- Correct: return UNKNOWN (can't determine applicability)
- Buggy: might return PASS (trigger appears false, so compliant)

### Hypothesis 3: Evidence Sufficiency

**Problem:** System may be treating missing EVIDENCE as FALSE rather than REVIEW_REQUIRED.

**Example:** If committee_minutes are missing:
- Trigger=TRUE (committee exists, approval given)
- Evidence=MISSING (no documentation)
- Correct: return REVIEW_REQUIRED
- Buggy: might return PASS (trigger met, evidence just not in system yet)

---

## Next Steps

1. Verify actual behavior against these hypotheses
2. Trace representative failures to identify exact divergence point
3. Build reference semantic implementation
4. Compare reference against current engine
5. If reference is correct, patch the engine
