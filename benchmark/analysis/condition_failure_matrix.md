# Condition Failure Matrix

- Scenarios analyzed: 73
- Scenarios with policy-status mismatches: 67
- Policy-status mismatch instances: 127

## Classification

- BENCHMARK_SEMANTIC_MISMATCH: 14
- GOLD_CONFLICT: 2
- LEGITIMATE_UNKNOWN: 111

## Most affected policies

- P010: 46
- P007: 26
- P003: 24
- P009: 13
- P006: 6
- P001: 6
- P011: 4
- P002: 1
- P005: 1

## Per-mismatch trace

### S024 / P002
- Route: `purchase_committee`
- Gold → system: `REVIEW_REQUIRED` → `NOT_EVALUATED`
- First divergence: `policy_scope`
- Classification: `GOLD_CONFLICT` (HIGH)
- Conditions: `{'satisfied': [], 'failed': [], 'unknown': [], 'missing_facts': []}`
- Explanation: P002 is titled/directly noted as Rule 154 direct procurement; P003 is the purchase-committee rule.

### S024 / P003
- Route: `purchase_committee`
- Gold → system: `REVIEW_REQUIRED` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P003_C1'], 'failed': [], 'unknown': ['P003_C2'], 'missing_facts': ['purchase_committee_formed', 'purchase_committee_approval']}`
- Explanation: Registry-required facts are unresolved (purchase_committee_formed, purchase_committee_approval); UNKNOWN propagation is required.

### S033 / P003
- Route: `purchase_committee`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P003_C1'], 'failed': [], 'unknown': ['P003_C2'], 'missing_facts': ['purchase_committee_formed', 'purchase_committee_approval']}`
- Explanation: Registry-required facts are unresolved (purchase_committee_formed, purchase_committee_approval); UNKNOWN propagation is required.

### S034 / P007
- Route: `standard_bidding`
- Gold → system: `NOT_APPLICABLE` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P007_C1'], 'failed': [], 'unknown': ['P007_C2', 'P007_C3'], 'missing_facts': ['tender_mode', 'bidder_count']}`
- Explanation: Registry-required facts are unresolved (tender_mode, bidder_count); UNKNOWN propagation is required.

### S034 / P010
- Route: `standard_bidding`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P010_C1'], 'failed': [], 'unknown': ['P010_C2'], 'missing_facts': ['e_procurement_used', 'tender_mode']}`
- Explanation: Registry-required facts are unresolved (e_procurement_used, tender_mode); UNKNOWN propagation is required.

### S035 / P010
- Route: `standard_bidding`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P010_C1'], 'failed': [], 'unknown': ['P010_C2'], 'missing_facts': ['e_procurement_used']}`
- Explanation: Registry-required facts are unresolved (e_procurement_used); UNKNOWN propagation is required.

### S036 / P006
- Route: `open_tender`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': [], 'failed': ['P006_C1'], 'unknown': ['P006_C2'], 'missing_facts': ['tender_mode', 'bidder_count']}`
- Explanation: Registry-required facts are unresolved (tender_mode, bidder_count); UNKNOWN propagation is required.

### S036 / P009
- Route: `open_tender`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P009_C2'], 'failed': ['P009_C1'], 'unknown': [], 'missing_facts': ['tender_mode']}`
- Explanation: Registry-required facts are unresolved (tender_mode); UNKNOWN propagation is required.

### S036 / P010
- Route: `open_tender`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P010_C1'], 'failed': [], 'unknown': ['P010_C2'], 'missing_facts': ['e_procurement_used', 'tender_mode']}`
- Explanation: Registry-required facts are unresolved (e_procurement_used, tender_mode); UNKNOWN propagation is required.

### S037 / P006
- Route: `open_tender`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P006_C1'], 'failed': [], 'unknown': ['P006_C2'], 'missing_facts': ['tender_mode', 'bidder_count']}`
- Explanation: Registry-required facts are unresolved (tender_mode, bidder_count); UNKNOWN propagation is required.

### S037 / P009
- Route: `open_tender`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P009_C1'], 'failed': [], 'unknown': ['P009_C2'], 'missing_facts': ['e_publish_done', 'tender_mode']}`
- Explanation: Registry-required facts are unresolved (e_publish_done, tender_mode); UNKNOWN propagation is required.

### S038 / P003
- Route: `purchase_committee`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P003_C1'], 'failed': [], 'unknown': ['P003_C2'], 'missing_facts': ['purchase_committee_formed', 'purchase_committee_approval']}`
- Explanation: Registry-required facts are unresolved (purchase_committee_formed, purchase_committee_approval); UNKNOWN propagation is required.

### S038 / P011
- Route: `purchase_committee`
- Gold → system: `REVIEW_REQUIRED` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P011_C1'], 'failed': [], 'unknown': ['P011_C2'], 'missing_facts': ['gem_exception_valid', 'outside_gem_evidence']}`
- Explanation: Registry-required facts are unresolved (gem_exception_valid, outside_gem_evidence); UNKNOWN propagation is required.

### S039 / P001
- Route: `purchase_committee`
- Gold → system: `PASS` → `NOT_EVALUATED`
- First divergence: `policy_scope`
- Classification: `BENCHMARK_SEMANTIC_MISMATCH` (MEDIUM)
- Conditions: `{'satisfied': [], 'failed': [], 'unknown': [], 'missing_facts': []}`
- Explanation: Frozen gold requires a policy outside the registry-backed route scope.

### S039 / P003
- Route: `purchase_committee`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P003_C1'], 'failed': [], 'unknown': ['P003_C2'], 'missing_facts': ['purchase_committee_formed', 'purchase_committee_approval']}`
- Explanation: Registry-required facts are unresolved (purchase_committee_formed, purchase_committee_approval); UNKNOWN propagation is required.

### S040 / P010
- Route: `standard_bidding`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P010_C1'], 'failed': [], 'unknown': ['P010_C2'], 'missing_facts': ['e_procurement_used']}`
- Explanation: Registry-required facts are unresolved (e_procurement_used); UNKNOWN propagation is required.

### S043 / P003
- Route: `purchase_committee`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P003_C1'], 'failed': [], 'unknown': ['P003_C2'], 'missing_facts': ['purchase_committee_formed', 'purchase_committee_approval']}`
- Explanation: Registry-required facts are unresolved (purchase_committee_formed, purchase_committee_approval); UNKNOWN propagation is required.

### S044 / P003
- Route: `purchase_committee`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P003_C1'], 'failed': [], 'unknown': ['P003_C2'], 'missing_facts': ['purchase_committee_approval']}`
- Explanation: Registry-required facts are unresolved (purchase_committee_approval); UNKNOWN propagation is required.

### S045 / P003
- Route: `purchase_committee`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P003_C1'], 'failed': [], 'unknown': ['P003_C2'], 'missing_facts': ['purchase_committee_approval']}`
- Explanation: Registry-required facts are unresolved (purchase_committee_approval); UNKNOWN propagation is required.

### S045 / P010
- Route: `purchase_committee`
- Gold → system: `PASS` → `NOT_EVALUATED`
- First divergence: `policy_scope`
- Classification: `BENCHMARK_SEMANTIC_MISMATCH` (MEDIUM)
- Conditions: `{'satisfied': [], 'failed': [], 'unknown': [], 'missing_facts': []}`
- Explanation: Frozen gold requires a policy outside the registry-backed route scope.

### S046 / P007
- Route: `standard_bidding`
- Gold → system: `NOT_APPLICABLE` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P007_C1'], 'failed': [], 'unknown': ['P007_C2', 'P007_C3'], 'missing_facts': ['tender_mode', 'bidder_count']}`
- Explanation: Registry-required facts are unresolved (tender_mode, bidder_count); UNKNOWN propagation is required.

### S046 / P010
- Route: `standard_bidding`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P010_C1'], 'failed': [], 'unknown': ['P010_C2'], 'missing_facts': ['e_procurement_used', 'tender_mode']}`
- Explanation: Registry-required facts are unresolved (e_procurement_used, tender_mode); UNKNOWN propagation is required.

### S047 / P007
- Route: `standard_bidding`
- Gold → system: `NOT_APPLICABLE` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P007_C1'], 'failed': ['P007_C2'], 'unknown': ['P007_C3'], 'missing_facts': ['bidder_count']}`
- Explanation: Registry-required facts are unresolved (bidder_count); UNKNOWN propagation is required.

### S047 / P010
- Route: `standard_bidding`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P010_C1'], 'failed': [], 'unknown': ['P010_C2'], 'missing_facts': ['e_procurement_used']}`
- Explanation: Registry-required facts are unresolved (e_procurement_used); UNKNOWN propagation is required.

### S048 / P009
- Route: `open_tender`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P009_C1'], 'failed': [], 'unknown': ['P009_C2'], 'missing_facts': ['e_publish_done']}`
- Explanation: Registry-required facts are unresolved (e_publish_done); UNKNOWN propagation is required.

### S048 / P010
- Route: `open_tender`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P010_C1'], 'failed': [], 'unknown': ['P010_C2'], 'missing_facts': ['e_procurement_used']}`
- Explanation: Registry-required facts are unresolved (e_procurement_used); UNKNOWN propagation is required.

### S049 / P009
- Route: `open_tender`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P009_C1'], 'failed': [], 'unknown': ['P009_C2'], 'missing_facts': ['e_publish_done']}`
- Explanation: Registry-required facts are unresolved (e_publish_done); UNKNOWN propagation is required.

### S049 / P010
- Route: `open_tender`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P010_C1'], 'failed': [], 'unknown': ['P010_C2'], 'missing_facts': ['e_procurement_used']}`
- Explanation: Registry-required facts are unresolved (e_procurement_used); UNKNOWN propagation is required.

### S050 / P003
- Route: `purchase_committee`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P003_C1'], 'failed': [], 'unknown': ['P003_C2'], 'missing_facts': ['purchase_committee_formed', 'purchase_committee_approval']}`
- Explanation: Registry-required facts are unresolved (purchase_committee_formed, purchase_committee_approval); UNKNOWN propagation is required.

### S051 / P003
- Route: `purchase_committee`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P003_C1'], 'failed': [], 'unknown': ['P003_C2'], 'missing_facts': ['purchase_committee_formed', 'purchase_committee_approval']}`
- Explanation: Registry-required facts are unresolved (purchase_committee_formed, purchase_committee_approval); UNKNOWN propagation is required.

### S051 / P010
- Route: `purchase_committee`
- Gold → system: `PASS` → `NOT_EVALUATED`
- First divergence: `policy_scope`
- Classification: `BENCHMARK_SEMANTIC_MISMATCH` (MEDIUM)
- Conditions: `{'satisfied': [], 'failed': [], 'unknown': [], 'missing_facts': []}`
- Explanation: Frozen gold requires a policy outside the registry-backed route scope.

### S052 / P007
- Route: `standard_bidding`
- Gold → system: `NOT_APPLICABLE` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P007_C1'], 'failed': [], 'unknown': ['P007_C2', 'P007_C3'], 'missing_facts': ['tender_mode', 'bidder_count']}`
- Explanation: Registry-required facts are unresolved (tender_mode, bidder_count); UNKNOWN propagation is required.

### S052 / P010
- Route: `standard_bidding`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P010_C1'], 'failed': [], 'unknown': ['P010_C2'], 'missing_facts': ['e_procurement_used', 'tender_mode']}`
- Explanation: Registry-required facts are unresolved (e_procurement_used, tender_mode); UNKNOWN propagation is required.

### S053 / P009
- Route: `open_tender`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P009_C1'], 'failed': [], 'unknown': ['P009_C2'], 'missing_facts': ['e_publish_done']}`
- Explanation: Registry-required facts are unresolved (e_publish_done); UNKNOWN propagation is required.

### S053 / P010
- Route: `open_tender`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P010_C1'], 'failed': [], 'unknown': ['P010_C2'], 'missing_facts': ['e_procurement_used']}`
- Explanation: Registry-required facts are unresolved (e_procurement_used); UNKNOWN propagation is required.

### S054 / P007
- Route: `standard_bidding`
- Gold → system: `NOT_APPLICABLE` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P007_C1'], 'failed': ['P007_C2'], 'unknown': ['P007_C3'], 'missing_facts': ['bidder_count']}`
- Explanation: Registry-required facts are unresolved (bidder_count); UNKNOWN propagation is required.

### S054 / P010
- Route: `standard_bidding`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P010_C1'], 'failed': [], 'unknown': ['P010_C2'], 'missing_facts': ['e_procurement_used']}`
- Explanation: Registry-required facts are unresolved (e_procurement_used); UNKNOWN propagation is required.

### S055 / P003
- Route: `purchase_committee`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': [], 'failed': ['P003_C1'], 'unknown': ['P003_C2'], 'missing_facts': ['purchase_committee_formed', 'purchase_committee_approval']}`
- Explanation: Registry-required facts are unresolved (purchase_committee_formed, purchase_committee_approval); UNKNOWN propagation is required.

### S055 / P010
- Route: `purchase_committee`
- Gold → system: `PASS` → `NOT_EVALUATED`
- First divergence: `policy_scope`
- Classification: `BENCHMARK_SEMANTIC_MISMATCH` (MEDIUM)
- Conditions: `{'satisfied': [], 'failed': [], 'unknown': [], 'missing_facts': []}`
- Explanation: Frozen gold requires a policy outside the registry-backed route scope.

### S056 / P003
- Route: `purchase_committee`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P003_C1'], 'failed': [], 'unknown': ['P003_C2'], 'missing_facts': ['purchase_committee_formed', 'purchase_committee_approval']}`
- Explanation: Registry-required facts are unresolved (purchase_committee_formed, purchase_committee_approval); UNKNOWN propagation is required.

### S057 / P003
- Route: `purchase_committee`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P003_C1'], 'failed': [], 'unknown': ['P003_C2'], 'missing_facts': ['purchase_committee_formed', 'purchase_committee_approval']}`
- Explanation: Registry-required facts are unresolved (purchase_committee_formed, purchase_committee_approval); UNKNOWN propagation is required.

### S058 / P007
- Route: `standard_bidding`
- Gold → system: `NOT_APPLICABLE` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P007_C1'], 'failed': [], 'unknown': ['P007_C2', 'P007_C3'], 'missing_facts': ['tender_mode', 'bidder_count']}`
- Explanation: Registry-required facts are unresolved (tender_mode, bidder_count); UNKNOWN propagation is required.

### S058 / P010
- Route: `standard_bidding`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P010_C1'], 'failed': [], 'unknown': ['P010_C2'], 'missing_facts': ['e_procurement_used', 'tender_mode']}`
- Explanation: Registry-required facts are unresolved (e_procurement_used, tender_mode); UNKNOWN propagation is required.

### S059 / P007
- Route: `standard_bidding`
- Gold → system: `NOT_APPLICABLE` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P007_C1'], 'failed': [], 'unknown': ['P007_C2', 'P007_C3'], 'missing_facts': ['tender_mode', 'bidder_count']}`
- Explanation: Registry-required facts are unresolved (tender_mode, bidder_count); UNKNOWN propagation is required.

### S059 / P010
- Route: `standard_bidding`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P010_C1'], 'failed': [], 'unknown': ['P010_C2'], 'missing_facts': ['e_procurement_used', 'tender_mode']}`
- Explanation: Registry-required facts are unresolved (e_procurement_used, tender_mode); UNKNOWN propagation is required.

### S060 / P007
- Route: `standard_bidding`
- Gold → system: `NOT_APPLICABLE` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P007_C1', 'P007_C2'], 'failed': [], 'unknown': ['P007_C3'], 'missing_facts': ['bidder_count']}`
- Explanation: Registry-required facts are unresolved (bidder_count); UNKNOWN propagation is required.

### S060 / P010
- Route: `standard_bidding`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P010_C1'], 'failed': [], 'unknown': ['P010_C2'], 'missing_facts': ['e_procurement_used']}`
- Explanation: Registry-required facts are unresolved (e_procurement_used); UNKNOWN propagation is required.

### S061 / P007
- Route: `standard_bidding`
- Gold → system: `NOT_APPLICABLE` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P007_C1'], 'failed': ['P007_C2'], 'unknown': ['P007_C3'], 'missing_facts': ['bidder_count']}`
- Explanation: Registry-required facts are unresolved (bidder_count); UNKNOWN propagation is required.

### S061 / P010
- Route: `standard_bidding`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P010_C1'], 'failed': [], 'unknown': ['P010_C2'], 'missing_facts': ['e_procurement_used']}`
- Explanation: Registry-required facts are unresolved (e_procurement_used); UNKNOWN propagation is required.

### S062 / P007
- Route: `standard_bidding`
- Gold → system: `NOT_APPLICABLE` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P007_C1'], 'failed': [], 'unknown': ['P007_C2', 'P007_C3'], 'missing_facts': ['tender_mode', 'bidder_count']}`
- Explanation: Registry-required facts are unresolved (tender_mode, bidder_count); UNKNOWN propagation is required.

### S062 / P010
- Route: `standard_bidding`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P010_C1'], 'failed': [], 'unknown': ['P010_C2'], 'missing_facts': ['e_procurement_used', 'tender_mode']}`
- Explanation: Registry-required facts are unresolved (e_procurement_used, tender_mode); UNKNOWN propagation is required.

### S062 / P011
- Route: `standard_bidding`
- Gold → system: `REVIEW_REQUIRED` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P011_C1'], 'failed': [], 'unknown': ['P011_C2'], 'missing_facts': ['gem_exception_valid', 'outside_gem_evidence']}`
- Explanation: Registry-required facts are unresolved (gem_exception_valid, outside_gem_evidence); UNKNOWN propagation is required.

### S063 / P007
- Route: `standard_bidding`
- Gold → system: `NOT_APPLICABLE` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P007_C1'], 'failed': [], 'unknown': ['P007_C2', 'P007_C3'], 'missing_facts': ['tender_mode', 'bidder_count']}`
- Explanation: Registry-required facts are unresolved (tender_mode, bidder_count); UNKNOWN propagation is required.

### S063 / P010
- Route: `standard_bidding`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P010_C1'], 'failed': [], 'unknown': ['P010_C2'], 'missing_facts': ['e_procurement_used', 'tender_mode']}`
- Explanation: Registry-required facts are unresolved (e_procurement_used, tender_mode); UNKNOWN propagation is required.

### S064 / P003
- Route: `purchase_committee`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P003_C1'], 'failed': [], 'unknown': ['P003_C2'], 'missing_facts': ['purchase_committee_formed', 'purchase_committee_approval']}`
- Explanation: Registry-required facts are unresolved (purchase_committee_formed, purchase_committee_approval); UNKNOWN propagation is required.

### S065 / P007
- Route: `standard_bidding`
- Gold → system: `NOT_APPLICABLE` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P007_C1'], 'failed': ['P007_C2'], 'unknown': ['P007_C3'], 'missing_facts': ['bidder_count']}`
- Explanation: Registry-required facts are unresolved (bidder_count); UNKNOWN propagation is required.

### S065 / P010
- Route: `standard_bidding`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P010_C1'], 'failed': [], 'unknown': ['P010_C2'], 'missing_facts': ['e_procurement_used']}`
- Explanation: Registry-required facts are unresolved (e_procurement_used); UNKNOWN propagation is required.

### S066 / P001
- Route: `purchase_committee`
- Gold → system: `UNKNOWN` → `NOT_EVALUATED`
- First divergence: `policy_scope`
- Classification: `BENCHMARK_SEMANTIC_MISMATCH` (MEDIUM)
- Conditions: `{'satisfied': [], 'failed': [], 'unknown': [], 'missing_facts': []}`
- Explanation: Frozen gold requires a policy outside the registry-backed route scope.

### S066 / P003
- Route: `purchase_committee`
- Gold → system: `REVIEW_REQUIRED` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P003_C1'], 'failed': [], 'unknown': ['P003_C2'], 'missing_facts': ['purchase_committee_approval']}`
- Explanation: Registry-required facts are unresolved (purchase_committee_approval); UNKNOWN propagation is required.

### S067 / P001
- Route: `standard_bidding`
- Gold → system: `UNKNOWN` → `NOT_EVALUATED`
- First divergence: `policy_scope`
- Classification: `BENCHMARK_SEMANTIC_MISMATCH` (MEDIUM)
- Conditions: `{'satisfied': [], 'failed': [], 'unknown': [], 'missing_facts': []}`
- Explanation: Frozen gold requires a policy outside the registry-backed route scope.

### S067 / P005
- Route: `standard_bidding`
- Gold → system: `REVIEW_REQUIRED` → `PASS`
- First divergence: `status_derivation`
- Classification: `BENCHMARK_SEMANTIC_MISMATCH` (MEDIUM)
- Conditions: `{'satisfied': ['P005_C1'], 'failed': [], 'unknown': [], 'missing_facts': []}`
- Explanation: The frozen status differs from the registry-driven engine outcome without a demonstrated runtime defect.

### S067 / P007
- Route: `standard_bidding`
- Gold → system: `NOT_APPLICABLE` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P007_C1'], 'failed': [], 'unknown': ['P007_C2', 'P007_C3'], 'missing_facts': ['tender_mode', 'bidder_count']}`
- Explanation: Registry-required facts are unresolved (tender_mode, bidder_count); UNKNOWN propagation is required.

### S067 / P010
- Route: `standard_bidding`
- Gold → system: `FAIL` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P010_C1'], 'failed': [], 'unknown': ['P010_C2'], 'missing_facts': ['e_procurement_used', 'tender_mode']}`
- Explanation: Registry-required facts are unresolved (e_procurement_used, tender_mode); UNKNOWN propagation is required.

### S068 / P007
- Route: `standard_bidding`
- Gold → system: `NOT_APPLICABLE` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P007_C1'], 'failed': [], 'unknown': ['P007_C2', 'P007_C3'], 'missing_facts': ['tender_mode', 'bidder_count']}`
- Explanation: Registry-required facts are unresolved (tender_mode, bidder_count); UNKNOWN propagation is required.

### S068 / P010
- Route: `standard_bidding`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P010_C1'], 'failed': [], 'unknown': ['P010_C2'], 'missing_facts': ['e_procurement_used', 'tender_mode']}`
- Explanation: Registry-required facts are unresolved (e_procurement_used, tender_mode); UNKNOWN propagation is required.

### S069 / P006
- Route: `open_tender`
- Gold → system: `FAIL` → `PASS`
- First divergence: `status_derivation`
- Classification: `BENCHMARK_SEMANTIC_MISMATCH` (MEDIUM)
- Conditions: `{'satisfied': ['P006_C1', 'P006_C2'], 'failed': [], 'unknown': [], 'missing_facts': ['bidder_count']}`
- Explanation: The frozen status differs from the registry-driven engine outcome without a demonstrated runtime defect.

### S069 / P009
- Route: `open_tender`
- Gold → system: `FAIL` → `PASS`
- First divergence: `status_derivation`
- Classification: `BENCHMARK_SEMANTIC_MISMATCH` (MEDIUM)
- Conditions: `{'satisfied': ['P009_C1', 'P009_C2'], 'failed': [], 'unknown': [], 'missing_facts': []}`
- Explanation: The frozen status differs from the registry-driven engine outcome without a demonstrated runtime defect.

### S069 / P010
- Route: `open_tender`
- Gold → system: `FAIL` → `PASS`
- First divergence: `status_derivation`
- Classification: `BENCHMARK_SEMANTIC_MISMATCH` (MEDIUM)
- Conditions: `{'satisfied': ['P010_C1', 'P010_C2'], 'failed': [], 'unknown': [], 'missing_facts': []}`
- Explanation: The frozen status differs from the registry-driven engine outcome without a demonstrated runtime defect.

### S070 / P001
- Route: `purchase_committee`
- Gold → system: `FAIL` → `NOT_EVALUATED`
- First divergence: `policy_scope`
- Classification: `BENCHMARK_SEMANTIC_MISMATCH` (MEDIUM)
- Conditions: `{'satisfied': [], 'failed': [], 'unknown': [], 'missing_facts': []}`
- Explanation: Frozen gold requires a policy outside the registry-backed route scope.

### S070 / P003
- Route: `purchase_committee`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P003_C1'], 'failed': [], 'unknown': ['P003_C2'], 'missing_facts': ['purchase_committee_formed', 'purchase_committee_approval']}`
- Explanation: Registry-required facts are unresolved (purchase_committee_formed, purchase_committee_approval); UNKNOWN propagation is required.

### S071 / P007
- Route: `standard_bidding`
- Gold → system: `NOT_APPLICABLE` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P007_C1', 'P007_C2'], 'failed': [], 'unknown': ['P007_C3'], 'missing_facts': ['bidder_count']}`
- Explanation: Registry-required facts are unresolved (bidder_count); UNKNOWN propagation is required.

### S071 / P010
- Route: `standard_bidding`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P010_C1'], 'failed': [], 'unknown': ['P010_C2'], 'missing_facts': ['e_procurement_used']}`
- Explanation: Registry-required facts are unresolved (e_procurement_used); UNKNOWN propagation is required.

### S072 / P007
- Route: `standard_bidding`
- Gold → system: `NOT_APPLICABLE` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P007_C1'], 'failed': [], 'unknown': ['P007_C2', 'P007_C3'], 'missing_facts': ['tender_mode', 'bidder_count']}`
- Explanation: Registry-required facts are unresolved (tender_mode, bidder_count); UNKNOWN propagation is required.

### S072 / P010
- Route: `standard_bidding`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P010_C1'], 'failed': [], 'unknown': ['P010_C2'], 'missing_facts': ['e_procurement_used', 'tender_mode']}`
- Explanation: Registry-required facts are unresolved (e_procurement_used, tender_mode); UNKNOWN propagation is required.

### S073 / P007
- Route: `standard_bidding`
- Gold → system: `NOT_APPLICABLE` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P007_C1', 'P007_C2'], 'failed': [], 'unknown': ['P007_C3'], 'missing_facts': ['bidder_count']}`
- Explanation: Registry-required facts are unresolved (bidder_count); UNKNOWN propagation is required.

### S073 / P010
- Route: `standard_bidding`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P010_C1'], 'failed': [], 'unknown': ['P010_C2'], 'missing_facts': ['e_procurement_used']}`
- Explanation: Registry-required facts are unresolved (e_procurement_used); UNKNOWN propagation is required.

### S074 / P003
- Route: `purchase_committee`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P003_C1'], 'failed': [], 'unknown': ['P003_C2'], 'missing_facts': ['purchase_committee_formed', 'purchase_committee_approval']}`
- Explanation: Registry-required facts are unresolved (purchase_committee_formed, purchase_committee_approval); UNKNOWN propagation is required.

### S075 / P007
- Route: `standard_bidding`
- Gold → system: `NOT_APPLICABLE` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P007_C1'], 'failed': [], 'unknown': ['P007_C2', 'P007_C3'], 'missing_facts': ['tender_mode', 'bidder_count']}`
- Explanation: Registry-required facts are unresolved (tender_mode, bidder_count); UNKNOWN propagation is required.

### S075 / P010
- Route: `standard_bidding`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P010_C1'], 'failed': [], 'unknown': ['P010_C2'], 'missing_facts': ['e_procurement_used', 'tender_mode']}`
- Explanation: Registry-required facts are unresolved (e_procurement_used, tender_mode); UNKNOWN propagation is required.

### S076 / P007
- Route: `standard_bidding`
- Gold → system: `NOT_APPLICABLE` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P007_C1'], 'failed': [], 'unknown': ['P007_C2', 'P007_C3'], 'missing_facts': ['tender_mode', 'bidder_count']}`
- Explanation: Registry-required facts are unresolved (tender_mode, bidder_count); UNKNOWN propagation is required.

### S076 / P010
- Route: `standard_bidding`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P010_C1'], 'failed': [], 'unknown': ['P010_C2'], 'missing_facts': ['e_procurement_used', 'tender_mode']}`
- Explanation: Registry-required facts are unresolved (e_procurement_used, tender_mode); UNKNOWN propagation is required.

### S077 / P009
- Route: `open_tender`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P009_C1'], 'failed': [], 'unknown': ['P009_C2'], 'missing_facts': ['e_publish_done']}`
- Explanation: Registry-required facts are unresolved (e_publish_done); UNKNOWN propagation is required.

### S077 / P010
- Route: `open_tender`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P010_C1'], 'failed': [], 'unknown': ['P010_C2'], 'missing_facts': ['e_procurement_used']}`
- Explanation: Registry-required facts are unresolved (e_procurement_used); UNKNOWN propagation is required.

### S078 / P010
- Route: `open_tender`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P010_C1'], 'failed': [], 'unknown': ['P010_C2'], 'missing_facts': ['e_procurement_used']}`
- Explanation: Registry-required facts are unresolved (e_procurement_used); UNKNOWN propagation is required.

### S079 / P001
- Route: `standard_bidding`
- Gold → system: `FAIL` → `NOT_EVALUATED`
- First divergence: `policy_scope`
- Classification: `BENCHMARK_SEMANTIC_MISMATCH` (MEDIUM)
- Conditions: `{'satisfied': [], 'failed': [], 'unknown': [], 'missing_facts': []}`
- Explanation: Frozen gold requires a policy outside the registry-backed route scope.

### S079 / P007
- Route: `standard_bidding`
- Gold → system: `NOT_APPLICABLE` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P007_C1'], 'failed': [], 'unknown': ['P007_C2', 'P007_C3'], 'missing_facts': ['tender_mode', 'bidder_count']}`
- Explanation: Registry-required facts are unresolved (tender_mode, bidder_count); UNKNOWN propagation is required.

### S079 / P010
- Route: `standard_bidding`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P010_C1'], 'failed': [], 'unknown': ['P010_C2'], 'missing_facts': ['e_procurement_used', 'tender_mode']}`
- Explanation: Registry-required facts are unresolved (e_procurement_used, tender_mode); UNKNOWN propagation is required.

### S079 / P011
- Route: `standard_bidding`
- Gold → system: `REVIEW_REQUIRED` → `FAIL`
- First divergence: `condition_evaluation`
- Classification: `GOLD_CONFLICT` (HIGH)
- Conditions: `{'satisfied': ['P011_C1'], 'failed': ['P011_C2'], 'unknown': [], 'missing_facts': []}`
- Explanation: An explicit negative fact (outside_gem_evidence, proprietary_status) supports the engine's non-compliant outcome.

### S080 / P009
- Route: `open_tender`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P009_C1'], 'failed': [], 'unknown': ['P009_C2'], 'missing_facts': ['e_publish_done']}`
- Explanation: Registry-required facts are unresolved (e_publish_done); UNKNOWN propagation is required.

### S080 / P010
- Route: `open_tender`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P010_C1'], 'failed': [], 'unknown': ['P010_C2'], 'missing_facts': ['e_procurement_used']}`
- Explanation: Registry-required facts are unresolved (e_procurement_used); UNKNOWN propagation is required.

### S081 / P007
- Route: `standard_bidding`
- Gold → system: `NOT_APPLICABLE` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': [], 'failed': ['P007_C1'], 'unknown': ['P007_C2', 'P007_C3'], 'missing_facts': ['tender_mode', 'bidder_count']}`
- Explanation: Registry-required facts are unresolved (tender_mode, bidder_count); UNKNOWN propagation is required.

### S081 / P009
- Route: `standard_bidding`
- Gold → system: `NOT_APPLICABLE` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P009_C1'], 'failed': [], 'unknown': ['P009_C2'], 'missing_facts': ['e_publish_done', 'tender_mode']}`
- Explanation: Registry-required facts are unresolved (e_publish_done, tender_mode); UNKNOWN propagation is required.

### S081 / P010
- Route: `standard_bidding`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P010_C1'], 'failed': [], 'unknown': ['P010_C2'], 'missing_facts': ['e_procurement_used', 'tender_mode']}`
- Explanation: Registry-required facts are unresolved (e_procurement_used, tender_mode); UNKNOWN propagation is required.

### S082 / P007
- Route: `standard_bidding`
- Gold → system: `NOT_APPLICABLE` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P007_C1'], 'failed': [], 'unknown': ['P007_C2', 'P007_C3'], 'missing_facts': ['tender_mode', 'bidder_count']}`
- Explanation: Registry-required facts are unresolved (tender_mode, bidder_count); UNKNOWN propagation is required.

### S082 / P010
- Route: `standard_bidding`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P010_C1'], 'failed': [], 'unknown': ['P010_C2'], 'missing_facts': ['e_procurement_used', 'tender_mode']}`
- Explanation: Registry-required facts are unresolved (e_procurement_used, tender_mode); UNKNOWN propagation is required.

### S083 / P007
- Route: `standard_bidding`
- Gold → system: `NOT_APPLICABLE` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P007_C1', 'P007_C2'], 'failed': [], 'unknown': ['P007_C3'], 'missing_facts': ['bidder_count']}`
- Explanation: Registry-required facts are unresolved (bidder_count); UNKNOWN propagation is required.

### S083 / P010
- Route: `standard_bidding`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P010_C1'], 'failed': [], 'unknown': ['P010_C2'], 'missing_facts': ['e_procurement_used']}`
- Explanation: Registry-required facts are unresolved (e_procurement_used); UNKNOWN propagation is required.

### S084 / P010
- Route: `open_tender`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P010_C1'], 'failed': [], 'unknown': ['P010_C2'], 'missing_facts': ['e_procurement_used']}`
- Explanation: Registry-required facts are unresolved (e_procurement_used); UNKNOWN propagation is required.

### S085 / P003
- Route: `purchase_committee`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': [], 'failed': ['P003_C1'], 'unknown': ['P003_C2'], 'missing_facts': ['purchase_committee_formed', 'purchase_committee_approval']}`
- Explanation: Registry-required facts are unresolved (purchase_committee_formed, purchase_committee_approval); UNKNOWN propagation is required.

### S086 / P003
- Route: `purchase_committee`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P003_C1'], 'failed': [], 'unknown': ['P003_C2'], 'missing_facts': ['purchase_committee_formed', 'purchase_committee_approval']}`
- Explanation: Registry-required facts are unresolved (purchase_committee_formed, purchase_committee_approval); UNKNOWN propagation is required.

### S087 / P003
- Route: `purchase_committee`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P003_C1'], 'failed': [], 'unknown': ['P003_C2'], 'missing_facts': ['purchase_committee_formed', 'purchase_committee_approval']}`
- Explanation: Registry-required facts are unresolved (purchase_committee_formed, purchase_committee_approval); UNKNOWN propagation is required.

### S088 / P009
- Route: `open_tender`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P009_C1'], 'failed': [], 'unknown': ['P009_C2'], 'missing_facts': ['e_publish_done']}`
- Explanation: Registry-required facts are unresolved (e_publish_done); UNKNOWN propagation is required.

### S088 / P010
- Route: `open_tender`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P010_C1'], 'failed': [], 'unknown': ['P010_C2'], 'missing_facts': ['e_procurement_used']}`
- Explanation: Registry-required facts are unresolved (e_procurement_used); UNKNOWN propagation is required.

### S089 / P006
- Route: `open_tender`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P006_C1'], 'failed': [], 'unknown': ['P006_C2'], 'missing_facts': ['tender_mode', 'bidder_count']}`
- Explanation: Registry-required facts are unresolved (tender_mode, bidder_count); UNKNOWN propagation is required.

### S089 / P010
- Route: `open_tender`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P010_C1'], 'failed': [], 'unknown': ['P010_C2'], 'missing_facts': ['e_procurement_used', 'tender_mode']}`
- Explanation: Registry-required facts are unresolved (e_procurement_used, tender_mode); UNKNOWN propagation is required.

### S090 / P001
- Route: `purchase_committee`
- Gold → system: `FAIL` → `NOT_EVALUATED`
- First divergence: `policy_scope`
- Classification: `BENCHMARK_SEMANTIC_MISMATCH` (MEDIUM)
- Conditions: `{'satisfied': [], 'failed': [], 'unknown': [], 'missing_facts': []}`
- Explanation: Frozen gold requires a policy outside the registry-backed route scope.

### S090 / P003
- Route: `purchase_committee`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P003_C1'], 'failed': [], 'unknown': ['P003_C2'], 'missing_facts': ['purchase_committee_formed', 'purchase_committee_approval']}`
- Explanation: Registry-required facts are unresolved (purchase_committee_formed, purchase_committee_approval); UNKNOWN propagation is required.

### S090 / P011
- Route: `purchase_committee`
- Gold → system: `REVIEW_REQUIRED` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P011_C1'], 'failed': [], 'unknown': ['P011_C2'], 'missing_facts': ['outside_gem_evidence']}`
- Explanation: Registry-required facts are unresolved (outside_gem_evidence); UNKNOWN propagation is required.

### S091 / P007
- Route: `standard_bidding`
- Gold → system: `NOT_APPLICABLE` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P007_C1'], 'failed': [], 'unknown': ['P007_C2', 'P007_C3'], 'missing_facts': ['tender_mode', 'bidder_count']}`
- Explanation: Registry-required facts are unresolved (tender_mode, bidder_count); UNKNOWN propagation is required.

### S091 / P010
- Route: `standard_bidding`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P010_C1'], 'failed': [], 'unknown': ['P010_C2'], 'missing_facts': ['e_procurement_used', 'tender_mode']}`
- Explanation: Registry-required facts are unresolved (e_procurement_used, tender_mode); UNKNOWN propagation is required.

### S092 / P007
- Route: `standard_bidding`
- Gold → system: `NOT_APPLICABLE` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P007_C1'], 'failed': [], 'unknown': ['P007_C2', 'P007_C3'], 'missing_facts': ['tender_mode', 'bidder_count']}`
- Explanation: Registry-required facts are unresolved (tender_mode, bidder_count); UNKNOWN propagation is required.

### S092 / P010
- Route: `standard_bidding`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P010_C1'], 'failed': [], 'unknown': ['P010_C2'], 'missing_facts': ['e_procurement_used', 'tender_mode']}`
- Explanation: Registry-required facts are unresolved (e_procurement_used, tender_mode); UNKNOWN propagation is required.

### S093 / P007
- Route: `standard_bidding`
- Gold → system: `NOT_APPLICABLE` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P007_C1'], 'failed': [], 'unknown': ['P007_C2', 'P007_C3'], 'missing_facts': ['tender_mode', 'bidder_count']}`
- Explanation: Registry-required facts are unresolved (tender_mode, bidder_count); UNKNOWN propagation is required.

### S093 / P010
- Route: `standard_bidding`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P010_C1'], 'failed': [], 'unknown': ['P010_C2'], 'missing_facts': ['e_procurement_used', 'tender_mode']}`
- Explanation: Registry-required facts are unresolved (e_procurement_used, tender_mode); UNKNOWN propagation is required.

### S094 / P003
- Route: `purchase_committee`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P003_C1'], 'failed': [], 'unknown': ['P003_C2'], 'missing_facts': ['purchase_committee_formed', 'purchase_committee_approval']}`
- Explanation: Registry-required facts are unresolved (purchase_committee_formed, purchase_committee_approval); UNKNOWN propagation is required.

### S095 / P009
- Route: `open_tender`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P009_C1'], 'failed': [], 'unknown': ['P009_C2'], 'missing_facts': ['e_publish_done']}`
- Explanation: Registry-required facts are unresolved (e_publish_done); UNKNOWN propagation is required.

### S095 / P010
- Route: `open_tender`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P010_C1'], 'failed': [], 'unknown': ['P010_C2'], 'missing_facts': ['e_procurement_used']}`
- Explanation: Registry-required facts are unresolved (e_procurement_used); UNKNOWN propagation is required.

### S096 / P003
- Route: `purchase_committee`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P003_C1'], 'failed': [], 'unknown': ['P003_C2'], 'missing_facts': ['purchase_committee_formed', 'purchase_committee_approval']}`
- Explanation: Registry-required facts are unresolved (purchase_committee_formed, purchase_committee_approval); UNKNOWN propagation is required.

### S097 / P003
- Route: `purchase_committee`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': [], 'failed': ['P003_C1'], 'unknown': ['P003_C2'], 'missing_facts': ['purchase_committee_formed', 'purchase_committee_approval']}`
- Explanation: Registry-required facts are unresolved (purchase_committee_formed, purchase_committee_approval); UNKNOWN propagation is required.

### S097 / P010
- Route: `purchase_committee`
- Gold → system: `PASS` → `NOT_EVALUATED`
- First divergence: `policy_scope`
- Classification: `BENCHMARK_SEMANTIC_MISMATCH` (MEDIUM)
- Conditions: `{'satisfied': [], 'failed': [], 'unknown': [], 'missing_facts': []}`
- Explanation: Frozen gold requires a policy outside the registry-backed route scope.

### S098 / P006
- Route: `open_tender`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P006_C2'], 'failed': ['P006_C1'], 'unknown': [], 'missing_facts': ['bidder_count']}`
- Explanation: Registry-required facts are unresolved (bidder_count); UNKNOWN propagation is required.

### S098 / P009
- Route: `open_tender`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': [], 'failed': ['P009_C1'], 'unknown': ['P009_C2'], 'missing_facts': ['e_publish_done']}`
- Explanation: Registry-required facts are unresolved (e_publish_done); UNKNOWN propagation is required.

### S098 / P010
- Route: `open_tender`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P010_C1'], 'failed': [], 'unknown': ['P010_C2'], 'missing_facts': ['e_procurement_used']}`
- Explanation: Registry-required facts are unresolved (e_procurement_used); UNKNOWN propagation is required.

### S099 / P006
- Route: `open_tender`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P006_C1'], 'failed': [], 'unknown': ['P006_C2'], 'missing_facts': ['tender_mode', 'bidder_count']}`
- Explanation: Registry-required facts are unresolved (tender_mode, bidder_count); UNKNOWN propagation is required.

### S099 / P009
- Route: `open_tender`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P009_C1'], 'failed': [], 'unknown': ['P009_C2'], 'missing_facts': ['e_publish_done', 'tender_mode']}`
- Explanation: Registry-required facts are unresolved (e_publish_done, tender_mode); UNKNOWN propagation is required.

### S099 / P010
- Route: `open_tender`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P010_C1'], 'failed': [], 'unknown': ['P010_C2'], 'missing_facts': ['e_procurement_used', 'tender_mode']}`
- Explanation: Registry-required facts are unresolved (e_procurement_used, tender_mode); UNKNOWN propagation is required.

### S100 / P003
- Route: `purchase_committee`
- Gold → system: `PASS` → `UNKNOWN`
- First divergence: `condition_evaluation`
- Classification: `LEGITIMATE_UNKNOWN` (HIGH)
- Conditions: `{'satisfied': ['P003_C1'], 'failed': [], 'unknown': ['P003_C2'], 'missing_facts': ['purchase_committee_formed', 'purchase_committee_approval']}`
- Explanation: Registry-required facts are unresolved (purchase_committee_formed, purchase_committee_approval); UNKNOWN propagation is required.
