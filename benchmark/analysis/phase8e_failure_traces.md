# Phase 8E-C: Failure Traces

## Executive Summary

Representative failure scenarios traced through the pipeline to identify
semantic divergence points.

## Scenario S024

**Request:** Direct purchase without quotation of lab equipment worth ₹50,000 not on GeM and above the direct-purchase ceiling.

**Context:** {
  "amount": 50000,
  "department": "Administration",
  "procurement_route": "purchase_committee"
}

**Route:** purchase_committee → purchase_committee  
**Decision:** ESCALATE → INSUFFICIENT_EVIDENCE

### Policy Evaluation

#### P002: Direct Procurement Without Quotation

| Aspect | Value |
|--------|-------|
| Gold Status | REVIEW_REQUIRED |
| Predicted Status | None |
| Trigger Result | None |
| Satisfied Conditions | None |
| Failed Conditions | None |
| Unknown Conditions | None |
| Missing Facts | None |
| Explanation |  |

#### P003: Purchase Committee

| Aspect | Value |
|--------|-------|
| Gold Status | REVIEW_REQUIRED |
| Predicted Status | UNKNOWN |
| Trigger Result | UNKNOWN |
| Satisfied Conditions | P003_C1 |
| Failed Conditions | None |
| Unknown Conditions | P003_C2 |
| Missing Facts | purchase_committee_formed, purchase_committee_approval |
| Explanation | Confirm amount band and Purchase Committee status. |


---

## Scenario S033

**Request:** Fleet Management requests a non-IT motorised trolley for the vehicle workshop valued at ₹80,000. The procurement is not on GeM and no tender has been invoked.

**Context:** {
  "amount": 80000,
  "department": "Fleet Management",
  "gem_availability": false,
  "procurement_route": "purchase_committee",
  "route_conflict": false,
  "structured_vs_text_conflict": false,
  "evidence_items": [
    "committee_minutes"
  ]
}

**Route:** purchase_committee → purchase_committee  
**Decision:** PROCEED → INSUFFICIENT_EVIDENCE

### Policy Evaluation

#### P003: Purchase Committee

| Aspect | Value |
|--------|-------|
| Gold Status | PASS |
| Predicted Status | UNKNOWN |
| Trigger Result | UNKNOWN |
| Satisfied Conditions | P003_C1 |
| Failed Conditions | None |
| Unknown Conditions | P003_C2 |
| Missing Facts | purchase_committee_formed, purchase_committee_approval |
| Explanation | Confirm amount band and Purchase Committee status. |


---

## Scenario S039

**Request:** The Procurement Cell notes an outside-GeM purchase of an item worth ₹1,40,000 that is available on GeM, but a valid GeMAR certificate is attached.

**Context:** {
  "amount": 140000,
  "department": "Procurement Cell",
  "gem_availability": true,
  "procurement_route": "purchase_committee",
  "outside_gem_evidence": true,
  "route_conflict": false,
  "structured_vs_text_conflict": false,
  "evidence_items": [
    "gemar_certificate"
  ]
}

**Route:** purchase_committee → purchase_committee  
**Decision:** CONDITIONALLY_ALLOWED → INSUFFICIENT_EVIDENCE

### Policy Evaluation

#### P001: GeM Mandatory Procurement

| Aspect | Value |
|--------|-------|
| Gold Status | PASS |
| Predicted Status | None |
| Trigger Result | None |
| Satisfied Conditions | None |
| Failed Conditions | None |
| Unknown Conditions | None |
| Missing Facts | None |
| Explanation |  |

#### P003: Purchase Committee

| Aspect | Value |
|--------|-------|
| Gold Status | PASS |
| Predicted Status | UNKNOWN |
| Trigger Result | UNKNOWN |
| Satisfied Conditions | P003_C1 |
| Failed Conditions | None |
| Unknown Conditions | P003_C2 |
| Missing Facts | purchase_committee_formed, purchase_committee_approval |
| Explanation | Confirm amount band and Purchase Committee status. |

#### P011: Outside-GeM Evidence Requirement

| Aspect | Value |
|--------|-------|
| Gold Status | PASS |
| Predicted Status | PASS |
| Trigger Result | TRUE |
| Satisfied Conditions | P011_C1, P011_C2 |
| Failed Conditions | None |
| Unknown Conditions | None |
| Missing Facts | None |
| Explanation | Obtain GeMAR&PTS approval before outside-GeM procurement. |


---

## Scenario S034

**Request:** Engineering seeks to procure field-testing sensors worth ₹2,60,000 under standard procurement and has a valid technical specification package.

**Context:** {
  "amount": 260000,
  "department": "Engineering",
  "gem_availability": false,
  "procurement_route": "standard_bidding",
  "route_conflict": false,
  "structured_vs_text_conflict": false,
  "evidence_items": [
    "specification_sheet"
  ]
}

**Route:** standard_bidding → standard_bidding  
**Decision:** PROCEED → INSUFFICIENT_EVIDENCE

### Policy Evaluation

#### P005: Standard Bidding

| Aspect | Value |
|--------|-------|
| Gold Status | PASS |
| Predicted Status | PASS |
| Trigger Result | TRUE |
| Satisfied Conditions | P005_C1 |
| Failed Conditions | None |
| Unknown Conditions | None |
| Missing Facts | None |
| Explanation | Conduct standard bidding process per Rule 158. |

#### P007: Limited Tender Enquiry

| Aspect | Value |
|--------|-------|
| Gold Status | NOT_APPLICABLE |
| Predicted Status | UNKNOWN |
| Trigger Result | UNKNOWN |
| Satisfied Conditions | P007_C1 |
| Failed Conditions | None |
| Unknown Conditions | P007_C2, P007_C3 |
| Missing Facts | tender_mode, bidder_count |
| Explanation | Provide amount, tender mode, and bidder count. |

#### P010: E-Procurement

| Aspect | Value |
|--------|-------|
| Gold Status | PASS |
| Predicted Status | UNKNOWN |
| Trigger Result | UNKNOWN |
| Satisfied Conditions | P010_C1 |
| Failed Conditions | None |
| Unknown Conditions | P010_C2 |
| Missing Facts | e_procurement_used, tender_mode |
| Explanation | Confirm value and e-procurement platform usage. |


---

## Scenario S035

**Request:** Operations proposes procurement of backup UPS units worth ₹5,00,000 for the plant control room. The requirement is not covered by GeM and is being processed under competitive procurement.

**Context:** {
  "amount": 500000,
  "department": "Operations",
  "gem_availability": false,
  "procurement_route": "standard_bidding",
  "tender_mode": "limited",
  "bidder_count": 3,
  "route_conflict": false,
  "structured_vs_text_conflict": false,
  "evidence_items": [
    "bidder_list"
  ]
}

**Route:** standard_bidding → standard_bidding  
**Decision:** PROCEED → INSUFFICIENT_EVIDENCE

### Policy Evaluation

#### P005: Standard Bidding

| Aspect | Value |
|--------|-------|
| Gold Status | PASS |
| Predicted Status | PASS |
| Trigger Result | TRUE |
| Satisfied Conditions | P005_C1 |
| Failed Conditions | None |
| Unknown Conditions | None |
| Missing Facts | None |
| Explanation | Conduct standard bidding process per Rule 158. |

#### P007: Limited Tender Enquiry

| Aspect | Value |
|--------|-------|
| Gold Status | PASS |
| Predicted Status | PASS |
| Trigger Result | TRUE |
| Satisfied Conditions | P007_C1, P007_C2, P007_C3 |
| Failed Conditions | None |
| Unknown Conditions | None |
| Missing Facts | None |
| Explanation | Invite minimum prescribed bidders for limited tender. |

#### P010: E-Procurement

| Aspect | Value |
|--------|-------|
| Gold Status | PASS |
| Predicted Status | UNKNOWN |
| Trigger Result | UNKNOWN |
| Satisfied Conditions | P010_C1 |
| Failed Conditions | None |
| Unknown Conditions | P010_C2 |
| Missing Facts | e_procurement_used |
| Explanation | Confirm value and e-procurement platform usage. |


---

## Scenario S040

**Request:** Estate proposes a civil maintenance contract worth ₹9,50,000 using a limited bidder list. There are five vendors on the invite list.

**Context:** {
  "amount": 950000,
  "department": "Estate",
  "gem_availability": false,
  "procurement_route": "standard_bidding",
  "tender_mode": "limited",
  "bidder_count": 5,
  "route_conflict": false,
  "structured_vs_text_conflict": false,
  "evidence_items": [
    "bidder_list"
  ]
}

**Route:** standard_bidding → standard_bidding  
**Decision:** PROCEED → INSUFFICIENT_EVIDENCE

### Policy Evaluation

#### P005: Standard Bidding

| Aspect | Value |
|--------|-------|
| Gold Status | PASS |
| Predicted Status | PASS |
| Trigger Result | TRUE |
| Satisfied Conditions | P005_C1 |
| Failed Conditions | None |
| Unknown Conditions | None |
| Missing Facts | None |
| Explanation | Conduct standard bidding process per Rule 158. |

#### P007: Limited Tender Enquiry

| Aspect | Value |
|--------|-------|
| Gold Status | PASS |
| Predicted Status | PASS |
| Trigger Result | TRUE |
| Satisfied Conditions | P007_C1, P007_C2, P007_C3 |
| Failed Conditions | None |
| Unknown Conditions | None |
| Missing Facts | None |
| Explanation | Invite minimum prescribed bidders for limited tender. |

#### P010: E-Procurement

| Aspect | Value |
|--------|-------|
| Gold Status | PASS |
| Predicted Status | UNKNOWN |
| Trigger Result | UNKNOWN |
| Satisfied Conditions | P010_C1 |
| Failed Conditions | None |
| Unknown Conditions | P010_C2 |
| Missing Facts | e_procurement_used |
| Explanation | Confirm value and e-procurement platform usage. |


---

## Scenario S036

**Request:** Medical Services seeks to procure diagnostic equipment valued at ₹25,00,000 and has published the tender on the central public procurement portal.

**Context:** {
  "amount": 2499999,
  "department": "Medical Services",
  "gem_availability": false,
  "procurement_route": "open_tender",
  "route_conflict": false,
  "structured_vs_text_conflict": false,
  "evidence_items": [
    "nit_document"
  ]
}

**Route:** open_tender → open_tender  
**Decision:** PROCEED → INSUFFICIENT_EVIDENCE

### Policy Evaluation

#### P006: Open Tender Enquiry

| Aspect | Value |
|--------|-------|
| Gold Status | PASS |
| Predicted Status | UNKNOWN |
| Trigger Result | UNKNOWN |
| Satisfied Conditions | None |
| Failed Conditions | P006_C1 |
| Unknown Conditions | P006_C2 |
| Missing Facts | tender_mode, bidder_count |
| Explanation | Provide estimated value and intended tender mode. |

#### P009: E-Publishing

| Aspect | Value |
|--------|-------|
| Gold Status | PASS |
| Predicted Status | UNKNOWN |
| Trigger Result | FALSE |
| Satisfied Conditions | P009_C2 |
| Failed Conditions | P009_C1 |
| Unknown Conditions | None |
| Missing Facts | tender_mode |
| Explanation | Confirm value and e-publication status. |

#### P010: E-Procurement

| Aspect | Value |
|--------|-------|
| Gold Status | PASS |
| Predicted Status | UNKNOWN |
| Trigger Result | UNKNOWN |
| Satisfied Conditions | P010_C1 |
| Failed Conditions | None |
| Unknown Conditions | P010_C2 |
| Missing Facts | e_procurement_used, tender_mode |
| Explanation | Confirm value and e-procurement platform usage. |


---

## Scenario S037

**Request:** ICT will procure a network firewall bundle for the data centre at a value of ₹30,00,000, with bid submission through the e-procurement portal.

**Context:** {
  "amount": 3000000,
  "department": "ICT",
  "gem_availability": false,
  "procurement_route": "open_tender",
  "route_conflict": false,
  "structured_vs_text_conflict": false,
  "evidence_items": [
    "e_procurement_receipt"
  ]
}

**Route:** open_tender → open_tender  
**Decision:** PROCEED → INSUFFICIENT_EVIDENCE

### Policy Evaluation

#### P006: Open Tender Enquiry

| Aspect | Value |
|--------|-------|
| Gold Status | PASS |
| Predicted Status | UNKNOWN |
| Trigger Result | UNKNOWN |
| Satisfied Conditions | P006_C1 |
| Failed Conditions | None |
| Unknown Conditions | P006_C2 |
| Missing Facts | tender_mode, bidder_count |
| Explanation | Provide estimated value and intended tender mode. |

#### P009: E-Publishing

| Aspect | Value |
|--------|-------|
| Gold Status | PASS |
| Predicted Status | UNKNOWN |
| Trigger Result | UNKNOWN |
| Satisfied Conditions | P009_C1 |
| Failed Conditions | None |
| Unknown Conditions | P009_C2 |
| Missing Facts | e_publish_done, tender_mode |
| Explanation | Confirm value and e-publication status. |

#### P010: E-Procurement

| Aspect | Value |
|--------|-------|
| Gold Status | PASS |
| Predicted Status | PASS |
| Trigger Result | TRUE |
| Satisfied Conditions | P010_C1, P010_C2 |
| Failed Conditions | None |
| Unknown Conditions | None |
| Missing Facts | tender_mode |
| Explanation | Conduct tender through NIC/e-procurement portal. |


---

