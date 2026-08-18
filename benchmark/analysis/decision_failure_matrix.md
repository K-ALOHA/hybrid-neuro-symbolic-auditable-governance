# Decision Failure Matrix

## Confirmed decision-layer bug

| Scenario | Route | Policy status | Gold | Before fix | Classification |
| --- | --- | --- | --- | --- | --- |
| direct_purchase_pass_requires_proceed_not_conditional_approval | direct_purchase | P002 = PASS | PROCEED | CONDITIONALLY_ALLOWED | CONFIRMED_CONTROLLER_BUG |
| single_tender_pass_requires_conditional_approval | single_tender | P008 = PASS | CONDITIONALLY_ALLOWED | CONDITIONALLY_ALLOWED | EXPECTED_EXCEPTION_BEHAVIOR |

## Interpretation

The direct-purchase case was incorrectly reinterpreted as an exception route even though the policy state was already compliant. This was a controller-level semantic bug, not a route-policy or policy-status issue.

The single-tender case remains a valid exception decision because it is a true exception route that requires authority validation and retains a conditional approval posture.
