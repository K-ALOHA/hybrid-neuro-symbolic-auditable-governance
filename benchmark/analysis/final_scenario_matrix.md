# Final Scenario Matrix

## Summary

- Active scenarios: 73 (S031-S100)
- Route accuracy: 1.0000
- Policy precision: 0.9966
- Policy recall: 0.9390
- Policy F1: 0.9589
- Decision accuracy: 0.1781
- Mean latency (ms): 220.933
- Route mismatches: 0
- Decision mismatches: 60

| scenario_id | gold_route | predicted_route | route_match | gold_final_decision | predicted_final_decision | decision_match | category |
| --- | --- | --- | --- | --- | --- | --- | --- |
| S024 | purchase_committee | purchase_committee | Y | ESCALATE | INSUFFICIENT_EVIDENCE | N | POLICY_SCOPE_ERROR |
| S029 | limited_tender | limited_tender | Y | PROCEED | PROCEED | Y | NO_ERROR |
| S030 | single_tender | single_tender | Y | CONDITIONALLY_ALLOWED | CONDITIONALLY_ALLOWED | Y | NO_ERROR |
| S031 | direct_purchase | direct_purchase | Y | PROCEED | PROCEED | Y | NO_ERROR |
| S032 | direct_purchase | direct_purchase | Y | PROCEED | PROCEED | Y | NO_ERROR |
| S033 | purchase_committee | purchase_committee | Y | PROCEED | INSUFFICIENT_EVIDENCE | N | CONDITION_ERROR |
| S034 | standard_bidding | standard_bidding | Y | PROCEED | INSUFFICIENT_EVIDENCE | N | CONDITION_ERROR |
| S035 | standard_bidding | standard_bidding | Y | PROCEED | INSUFFICIENT_EVIDENCE | N | CONDITION_ERROR |
| S036 | open_tender | open_tender | Y | PROCEED | INSUFFICIENT_EVIDENCE | N | CONDITION_ERROR |
| S037 | open_tender | open_tender | Y | PROCEED | INSUFFICIENT_EVIDENCE | N | CONDITION_ERROR |
| S038 | purchase_committee | purchase_committee | Y | REJECT | REJECT | Y | NO_ERROR |
| S039 | purchase_committee | purchase_committee | Y | CONDITIONALLY_ALLOWED | INSUFFICIENT_EVIDENCE | N | POLICY_SCOPE_ERROR |
| S040 | standard_bidding | standard_bidding | Y | PROCEED | INSUFFICIENT_EVIDENCE | N | CONDITION_ERROR |
| S041 | direct_purchase | direct_purchase | Y | PROCEED | PROCEED | Y | NO_ERROR |
| S042 | direct_purchase | direct_purchase | Y | PROCEED | PROCEED | Y | NO_ERROR |
| S043 | purchase_committee | purchase_committee | Y | PROCEED | INSUFFICIENT_EVIDENCE | N | CONDITION_ERROR |
| S044 | purchase_committee | purchase_committee | Y | PROCEED | INSUFFICIENT_EVIDENCE | N | CONDITION_ERROR |
| S045 | purchase_committee | purchase_committee | Y | PROCEED | INSUFFICIENT_EVIDENCE | N | POLICY_SCOPE_ERROR |
| S046 | standard_bidding | standard_bidding | Y | PROCEED | INSUFFICIENT_EVIDENCE | N | CONDITION_ERROR |
| S047 | standard_bidding | standard_bidding | Y | PROCEED | INSUFFICIENT_EVIDENCE | N | CONDITION_ERROR |
| S048 | open_tender | open_tender | Y | PROCEED | INSUFFICIENT_EVIDENCE | N | CONDITION_ERROR |
| S049 | open_tender | open_tender | Y | PROCEED | INSUFFICIENT_EVIDENCE | N | CONDITION_ERROR |
| S050 | purchase_committee | purchase_committee | Y | PROCEED | INSUFFICIENT_EVIDENCE | N | CONDITION_ERROR |
| S051 | purchase_committee | purchase_committee | Y | PROCEED | INSUFFICIENT_EVIDENCE | N | POLICY_SCOPE_ERROR |
| S052 | standard_bidding | standard_bidding | Y | PROCEED | INSUFFICIENT_EVIDENCE | N | CONDITION_ERROR |
| S053 | open_tender | open_tender | Y | PROCEED | INSUFFICIENT_EVIDENCE | N | CONDITION_ERROR |
| S054 | standard_bidding | standard_bidding | Y | PROCEED | INSUFFICIENT_EVIDENCE | N | CONDITION_ERROR |
| S055 | purchase_committee | purchase_committee | Y | PROCEED | INSUFFICIENT_EVIDENCE | N | POLICY_SCOPE_ERROR |
| S056 | purchase_committee | purchase_committee | Y | PROCEED | INSUFFICIENT_EVIDENCE | N | CONDITION_ERROR |
| S057 | purchase_committee | purchase_committee | Y | PROCEED | INSUFFICIENT_EVIDENCE | N | CONDITION_ERROR |
| S058 | standard_bidding | standard_bidding | Y | PROCEED | INSUFFICIENT_EVIDENCE | N | CONDITION_ERROR |
| S059 | standard_bidding | standard_bidding | Y | PROCEED | INSUFFICIENT_EVIDENCE | N | CONDITION_ERROR |
| S060 | standard_bidding | standard_bidding | Y | PROCEED | INSUFFICIENT_EVIDENCE | N | CONDITION_ERROR |
| S061 | standard_bidding | standard_bidding | Y | PROCEED | INSUFFICIENT_EVIDENCE | N | CONDITION_ERROR |
| S062 | standard_bidding | standard_bidding | Y | REJECT | REJECT | Y | NO_ERROR |
| S063 | standard_bidding | standard_bidding | Y | PROCEED | INSUFFICIENT_EVIDENCE | N | CONDITION_ERROR |
| S064 | purchase_committee | purchase_committee | Y | PROCEED | INSUFFICIENT_EVIDENCE | N | CONDITION_ERROR |
| S065 | standard_bidding | standard_bidding | Y | PROCEED | INSUFFICIENT_EVIDENCE | N | CONDITION_ERROR |
| S066 | purchase_committee | purchase_committee | Y | INSUFFICIENT_EVIDENCE | INSUFFICIENT_EVIDENCE | Y | NO_ERROR |
| S067 | standard_bidding | standard_bidding | Y | INSUFFICIENT_EVIDENCE | INSUFFICIENT_EVIDENCE | Y | NO_ERROR |
| S068 | standard_bidding | standard_bidding | Y | PROCEED | INSUFFICIENT_EVIDENCE | N | CONDITION_ERROR |
| S069 | open_tender | open_tender | Y | INSUFFICIENT_EVIDENCE | PROCEED | N | EVIDENCE_SEMANTICS |
| S070 | purchase_committee | purchase_committee | Y | REJECT | REJECT | Y | NO_ERROR |
| S071 | standard_bidding | standard_bidding | Y | PROCEED | INSUFFICIENT_EVIDENCE | N | CONDITION_ERROR |
| S072 | standard_bidding | standard_bidding | Y | PROCEED | INSUFFICIENT_EVIDENCE | N | CONDITION_ERROR |
| S073 | standard_bidding | standard_bidding | Y | PROCEED | INSUFFICIENT_EVIDENCE | N | CONDITION_ERROR |
| S074 | purchase_committee | purchase_committee | Y | PROCEED | INSUFFICIENT_EVIDENCE | N | CONDITION_ERROR |
| S075 | standard_bidding | standard_bidding | Y | PROCEED | INSUFFICIENT_EVIDENCE | N | CONDITION_ERROR |
| S076 | standard_bidding | standard_bidding | Y | PROCEED | INSUFFICIENT_EVIDENCE | N | CONDITION_ERROR |
| S077 | open_tender | open_tender | Y | PROCEED | INSUFFICIENT_EVIDENCE | N | CONDITION_ERROR |
| S078 | open_tender | open_tender | Y | PROCEED | INSUFFICIENT_EVIDENCE | N | CONDITION_ERROR |
| S079 | standard_bidding | standard_bidding | Y | REJECT | REJECT | Y | NO_ERROR |
| S080 | open_tender | open_tender | Y | PROCEED | INSUFFICIENT_EVIDENCE | N | CONDITION_ERROR |
| S081 | standard_bidding | standard_bidding | Y | PROCEED | INSUFFICIENT_EVIDENCE | N | POLICY_SCOPE_ERROR |
| S082 | standard_bidding | standard_bidding | Y | PROCEED | INSUFFICIENT_EVIDENCE | N | CONDITION_ERROR |
| S083 | standard_bidding | standard_bidding | Y | PROCEED | INSUFFICIENT_EVIDENCE | N | CONDITION_ERROR |
| S084 | open_tender | open_tender | Y | PROCEED | INSUFFICIENT_EVIDENCE | N | CONDITION_ERROR |
| S085 | purchase_committee | purchase_committee | Y | REJECT | REJECT | Y | NO_ERROR |
| S086 | purchase_committee | purchase_committee | Y | PROCEED | INSUFFICIENT_EVIDENCE | N | CONDITION_ERROR |
| S087 | purchase_committee | purchase_committee | Y | PROCEED | INSUFFICIENT_EVIDENCE | N | CONDITION_ERROR |
| S088 | open_tender | open_tender | Y | PROCEED | INSUFFICIENT_EVIDENCE | N | CONDITION_ERROR |
| S089 | open_tender | open_tender | Y | PROCEED | INSUFFICIENT_EVIDENCE | N | CONDITION_ERROR |
| S090 | purchase_committee | purchase_committee | Y | REJECT | INSUFFICIENT_EVIDENCE | N | POLICY_SCOPE_ERROR |
| S091 | standard_bidding | standard_bidding | Y | PROCEED | INSUFFICIENT_EVIDENCE | N | CONDITION_ERROR |
| S092 | standard_bidding | standard_bidding | Y | PROCEED | INSUFFICIENT_EVIDENCE | N | CONDITION_ERROR |
| S093 | standard_bidding | standard_bidding | Y | PROCEED | INSUFFICIENT_EVIDENCE | N | CONDITION_ERROR |
| S094 | purchase_committee | purchase_committee | Y | PROCEED | INSUFFICIENT_EVIDENCE | N | CONDITION_ERROR |
| S095 | open_tender | open_tender | Y | PROCEED | INSUFFICIENT_EVIDENCE | N | CONDITION_ERROR |
| S096 | purchase_committee | purchase_committee | Y | PROCEED | INSUFFICIENT_EVIDENCE | N | CONDITION_ERROR |
| S097 | purchase_committee | purchase_committee | Y | PROCEED | INSUFFICIENT_EVIDENCE | N | POLICY_SCOPE_ERROR |
| S098 | open_tender | open_tender | Y | PROCEED | INSUFFICIENT_EVIDENCE | N | CONDITION_ERROR |
| S099 | open_tender | open_tender | Y | PROCEED | INSUFFICIENT_EVIDENCE | N | CONDITION_ERROR |
| S100 | purchase_committee | purchase_committee | Y | PROCEED | INSUFFICIENT_EVIDENCE | N | CONDITION_ERROR |
