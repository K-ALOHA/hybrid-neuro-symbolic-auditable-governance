## Appendix: Scenario-by-Scenario Failure Matrix

### Legend
- **Primary Category:** First failure type encountered in scenario
- **Mismatch Count:** Number of policies with status divergence
- **Categories:** CONDITION_EVALUATION | POLICY_SCOPE | THRESHOLD_SEMANTICS | EVIDENCE_SEMANTICS | UNKNOWN

### Full Scenario Matrix (66 scenarios with failures)

| Scenario | Route | Amount | Category | Mismatches | Policies | Gold Policies |
|----------|-------|--------|----------|------------|----------|---------------|
| S036 | open_tender | 2,499,999 | **CONDITION_EVALUATION** | 3 | P006,P009,P010 | P006,P009,P010 |
| S037 | open_tender | 3,000,000 | **CONDITION_EVALUATION** | 2 | P006,P009,P010 | P006,P009,P010 |
| S048 | open_tender | 2,500,000 | **CONDITION_EVALUATION** | 2 | P006,P009,P010 | P006,P009,P010 |
| S049 | open_tender | 2,500,001 | **CONDITION_EVALUATION** | 2 | P006,P009,P010 | P006,P009,P010 |
| S053 | open_tender | 2,500,002 | **CONDITION_EVALUATION** | 2 | P006,P009,P010 | P006,P009,P010 |
| S077 | open_tender | 3,100,000 | **CONDITION_EVALUATION** | 2 | P006,P009,P010 | P006,P009,P010 |
| S078 | open_tender | 4,500,000 | **CONDITION_EVALUATION** | 1 | P006,P009,P010 | P006,P009,P010 |
| S080 | open_tender | 2,750,000 | **CONDITION_EVALUATION** | 2 | P006,P009,P010 | P006,P009,P010 |
| S084 | open_tender | 2,500,000 | **CONDITION_EVALUATION** | 1 | P006,P009,P010 | P006,P009,P010 |
| S088 | open_tender | 2,800,000 | **CONDITION_EVALUATION** | 2 | P006,P009,P010 | P006,P009,P010 |
| S089 | open_tender | 2,999,991 | **CONDITION_EVALUATION** | 2 | P006,P009,P010 | P006,P009,P010 |
| S095 | open_tender | 4,000,000 | **CONDITION_EVALUATION** | 2 | P006,P009,P010 | P006,P009,P010 |
| S098 | open_tender | 2,499,991 | **CONDITION_EVALUATION** | 3 | P006,P009,P010 | P006,P009,P010 |
| S099 | open_tender | 2,750,000 | **CONDITION_EVALUATION** | 3 | P006,P009,P010 | P006,P009,P010 |
| S024 | purchase_committee | 50,000 | **EVIDENCE_SEMANTICS** | 2 | P002,P003 | P002,P003 |
| S033 | purchase_committee | 80,000 | **POLICY_SCOPE** | 2 | P002,P003 | P003 |
| S034 | standard_bidding | 260,000 | **POLICY_SCOPE** | 5 | P005,P006,P007,P008,P009,P010 | P005,P007,P010 |
| S035 | standard_bidding | 500,000 | **POLICY_SCOPE** | 4 | P005,P006,P007,P008,P009,P010 | P005,P007,P010 |
| S038 | purchase_committee | 45,000 | **POLICY_SCOPE** | 4 | P001,P002,P003 | P001,P003,P011 |
| S039 | purchase_committee | 140,000 | **POLICY_SCOPE** | 4 | P002,P003 | P001,P003,P011 |
| S040 | standard_bidding | 950,000 | **POLICY_SCOPE** | 4 | P005,P006,P007,P008,P009,P010 | P005,P007,P010 |
| S043 | purchase_committee | 25,001 | **POLICY_SCOPE** | 2 | P002,P003 | P003 |
| S044 | purchase_committee | 249,998 | **POLICY_SCOPE** | 2 | P002,P003 | P003 |
| S045 | purchase_committee | 250,000 | **POLICY_SCOPE** | 3 | P002,P003 | P003,P010 |
| S046 | standard_bidding | 250,001 | **POLICY_SCOPE** | 5 | P005,P006,P007,P008,P009,P010 | P005,P007,P010 |
| S047 | standard_bidding | 2,499,999 | **POLICY_SCOPE** | 5 | P005,P006,P007,P008,P009,P010 | P005,P007,P010 |
| S050 | purchase_committee | 249,997 | **POLICY_SCOPE** | 2 | P002,P003 | P003 |
| S051 | purchase_committee | 249,999 | **POLICY_SCOPE** | 3 | P002,P003 | P003,P010 |
| S052 | standard_bidding | 2,499,998 | **POLICY_SCOPE** | 5 | P005,P006,P007,P008,P009,P010 | P005,P007,P010 |
| S054 | standard_bidding | 250,002 | **POLICY_SCOPE** | 5 | P005,P006,P007,P008,P009,P010 | P005,P007,P010 |
| S055 | purchase_committee | 250,003 | **POLICY_SCOPE** | 3 | P002,P003 | P003,P010 |
| S056 | purchase_committee | 140,000 | **POLICY_SCOPE** | 2 | P002,P003 | P003 |
| S057 | purchase_committee | 180,000 | **POLICY_SCOPE** | 2 | P002,P003 | P003 |
| S058 | standard_bidding | 700,000 | **POLICY_SCOPE** | 5 | P005,P006,P007,P008,P009,P010 | P005,P007,P010 |
| S059 | standard_bidding | 260,001 | **POLICY_SCOPE** | 5 | P005,P006,P007,P008,P009,P010 | P005,P007,P010 |
| S060 | standard_bidding | 800,000 | **POLICY_SCOPE** | 5 | P005,P006,P007,P008,P009,P010 | P005,P007,P010 |
| S061 | standard_bidding | 2,100,000 | **POLICY_SCOPE** | 5 | P005,P006,P007,P008,P009,P010 | P005,P007,P010 |
| S063 | standard_bidding | 500,000 | **POLICY_SCOPE** | 5 | P005,P006,P007,P008,P009,P010 | P005,P007,P010 |
| S064 | purchase_committee | 185,000 | **POLICY_SCOPE** | 2 | P002,P003 | P003 |
| S065 | standard_bidding | 450,000 | **POLICY_SCOPE** | 5 | P005,P006,P007,P008,P009,P010 | P005,P007,P010 |
| S066 | purchase_committee | 220,000 | **POLICY_SCOPE** | 3 | P002,P003 | P001,P003 |
| S067 | standard_bidding | 520,000 | **POLICY_SCOPE** | 6 | P005,P006,P007,P008,P009,P010 | P001,P005,P007,P010 |
| S068 | standard_bidding | 300,000 | **POLICY_SCOPE** | 5 | P005,P006,P007,P008,P009,P010 | P005,P007,P010 |
| S070 | purchase_committee | 120,000 | **POLICY_SCOPE** | 4 | P002,P003 | P001,P003,P011 |
| S071 | standard_bidding | 410,000 | **POLICY_SCOPE** | 5 | P005,P006,P007,P008,P009,P010 | P005,P007,P010 |
| S072 | standard_bidding | 600,000 | **POLICY_SCOPE** | 5 | P005,P006,P007,P008,P009,P010 | P005,P007,P010 |
| S073 | standard_bidding | 750,000 | **POLICY_SCOPE** | 5 | P005,P006,P007,P008,P009,P010 | P005,P007,P010 |
| S074 | purchase_committee | 160,000 | **POLICY_SCOPE** | 2 | P002,P003 | P003 |
| S075 | standard_bidding | 280,000 | **POLICY_SCOPE** | 5 | P005,P006,P007,P008,P009,P010 | P005,P007,P010 |
| S076 | standard_bidding | 290,000 | **POLICY_SCOPE** | 5 | P005,P006,P007,P008,P009,P010 | P005,P007,P010 |
| S079 | standard_bidding | 260,000 | **POLICY_SCOPE** | 7 | P005,P006,P007,P008,P009,P010 | P001,P005,P007,P010,P011 |
| S081 | standard_bidding | 1,400,000 | **POLICY_SCOPE** | 5 | P005,P006,P007,P008,P009,P010 | P005,P007,P010 |
| S082 | standard_bidding | 320,000 | **POLICY_SCOPE** | 5 | P005,P006,P007,P008,P009,P010 | P005,P007,P010 |
| S083 | standard_bidding | 599,991 | **POLICY_SCOPE** | 5 | P005,P006,P007,P008,P009,P010 | P005,P007,P010 |
| S085 | purchase_committee | 150,000 | **POLICY_SCOPE** | 4 | P001,P002,P003 | P001,P003,P011 |
| S086 | purchase_committee | 95,000 | **POLICY_SCOPE** | 2 | P002,P003 | P003 |
| S087 | purchase_committee | 220,000 | **POLICY_SCOPE** | 2 | P002,P003 | P003 |
| S090 | purchase_committee | 175,000 | **POLICY_SCOPE** | 4 | P002,P003 | P001,P003,P011 |
| S091 | standard_bidding | 259,991 | **POLICY_SCOPE** | 5 | P005,P006,P007,P008,P009,P010 | P005,P007,P010 |
| S092 | standard_bidding | 550,000 | **POLICY_SCOPE** | 5 | P005,P006,P007,P008,P009,P010 | P005,P007,P010 |
| S093 | standard_bidding | 315,000 | **POLICY_SCOPE** | 5 | P005,P006,P007,P008,P009,P010 | P005,P007,P010 |
| S094 | purchase_committee | 230,000 | **POLICY_SCOPE** | 2 | P002,P003 | P003 |
| S096 | purchase_committee | 245,000 | **POLICY_SCOPE** | 2 | P002,P003 | P003 |
| S097 | purchase_committee | 250,001 | **POLICY_SCOPE** | 3 | P002,P003 | P003,P010 |
| S100 | purchase_committee | 240,000 | **POLICY_SCOPE** | 2 | P002,P003 | P003 |
| S062 | standard_bidding | 300,000 | **THRESHOLD_SEMANTICS** | 7 | P001,P005,P006,P007,P008,P009,P010 | P001,P005,P007,P010,P011 |