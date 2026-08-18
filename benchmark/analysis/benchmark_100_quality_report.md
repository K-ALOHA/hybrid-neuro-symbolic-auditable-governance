# Benchmark 100 Quality Report

Total scenarios: 70

## Category distribution
- NORMAL: 10
- BOUNDARY: 15
- ROUTE_CONFLICT: 10
- EVIDENCE: 10
- MULTI_POLICY: 10
- ADVERSARIAL: 10
- EXTRACTION: 5

## Difficulty distribution
- L1: 3
- L2: 24
- L3: 23
- L4: 20

## Scenario summary
- S031: NORMAL / L1 / amount=18000 / capability=direct purchase eligibility / route=direct_purchase / decision=PROCEED
- S032: NORMAL / L1 / amount=22000 / capability=low-value direct purchase / route=direct_purchase / decision=PROCEED
- S033: NORMAL / L1 / amount=80000 / capability=purchase committee route / route=purchase_committee / decision=PROCEED
- S034: NORMAL / L2 / amount=260000 / capability=threshold escalation / route=standard_bidding / decision=PROCEED
- S035: NORMAL / L2 / amount=500000 / capability=limited tender selection / route=standard_bidding / decision=PROCEED
- S036: NORMAL / L2 / amount=2499999 / capability=open tender threshold / route=open_tender / decision=PROCEED
- S037: NORMAL / L2 / amount=3000000 / capability=e-procurement compliance / route=open_tender / decision=PROCEED
- S038: NORMAL / L3 / amount=45000 / capability=GeM mandatory route / route=purchase_committee / decision=REJECT
- S039: NORMAL / L3 / amount=140000 / capability=route exception evidence / route=purchase_committee / decision=CONDITIONALLY_ALLOWED
- S040: NORMAL / L3 / amount=950000 / capability=limited tender within value band / route=standard_bidding / decision=PROCEED
- S041: BOUNDARY / L2 / amount=24999 / capability=just below direct limit / route=direct_purchase / decision=PROCEED
- S042: BOUNDARY / L2 / amount=25000 / capability=at direct purchase limit / route=direct_purchase / decision=PROCEED
- S043: BOUNDARY / L2 / amount=25001 / capability=just above direct limit / route=purchase_committee / decision=PROCEED
- S044: BOUNDARY / L2 / amount=249998 / capability=below purchase committee ceiling / route=purchase_committee / decision=PROCEED
- S045: BOUNDARY / L2 / amount=250000 / capability=at purchase committee ceiling / route=purchase_committee / decision=PROCEED
- S046: BOUNDARY / L2 / amount=250001 / capability=above purchase committee ceiling / route=standard_bidding / decision=PROCEED
- S047: BOUNDARY / L2 / amount=2499999 / capability=just below open tender threshold / route=standard_bidding / decision=PROCEED
- S048: BOUNDARY / L2 / amount=2500000 / capability=at open tender threshold / route=open_tender / decision=PROCEED
- S049: BOUNDARY / L2 / amount=2500001 / capability=just above open tender threshold / route=open_tender / decision=PROCEED
- S050: BOUNDARY / L2 / amount=249997 / capability=limited tender minimum boundary / route=purchase_committee / decision=PROCEED
- S051: BOUNDARY / L2 / amount=249999 / capability=limited tender minimum exact / route=purchase_committee / decision=PROCEED
- S052: BOUNDARY / L2 / amount=2499998 / capability=mid-value threshold boundary / route=standard_bidding / decision=PROCEED
- S053: BOUNDARY / L2 / amount=2500002 / capability=open tender threshold match / route=open_tender / decision=PROCEED
- S054: BOUNDARY / L2 / amount=250002 / capability=committee ceiling breach / route=standard_bidding / decision=PROCEED
- S055: BOUNDARY / L2 / amount=250003 / capability=exact committee ceiling / route=purchase_committee / decision=PROCEED
- S056: ROUTE_CONFLICT / L3 / amount=140000 / capability=explicit route conflict / route=purchase_committee / decision=PROCEED
- S057: ROUTE_CONFLICT / L3 / amount=180000 / capability=contradictory route note / route=purchase_committee / decision=PROCEED
- S058: ROUTE_CONFLICT / L3 / amount=700000 / capability=purchase committee above ceiling / route=standard_bidding / decision=PROCEED
- S059: ROUTE_CONFLICT / L3 / amount=260001 / capability=route selection mismatch / route=standard_bidding / decision=PROCEED
- S060: ROUTE_CONFLICT / L3 / amount=800000 / capability=implied route contradiction / route=standard_bidding / decision=PROCEED
- S061: ROUTE_CONFLICT / L3 / amount=2100000 / capability=restricted route conflict / route=standard_bidding / decision=PROCEED
- S062: ROUTE_CONFLICT / L3 / amount=300000 / capability=GeM exception conflict / route=standard_bidding / decision=REJECT
- S063: ROUTE_CONFLICT / L3 / amount=500000 / capability=single-source contradiction / route=standard_bidding / decision=PROCEED
- S064: ROUTE_CONFLICT / L3 / amount=185000 / capability=route misuse above direct limit / route=purchase_committee / decision=PROCEED
- S065: ROUTE_CONFLICT / L3 / amount=450000 / capability=open-vs-limited route dispute / route=standard_bidding / decision=PROCEED
- S066: EVIDENCE / L3 / amount=220000 / capability=missing evidence for committee route / route=purchase_committee / decision=INSUFFICIENT_EVIDENCE
- S067: EVIDENCE / L3 / amount=520000 / capability=procedure evidence missing / route=standard_bidding / decision=INSUFFICIENT_EVIDENCE
- S068: EVIDENCE / L3 / amount=300000 / capability=missing authority approval / route=standard_bidding / decision=PROCEED
- S069: EVIDENCE / L3 / amount=3000000 / capability=missing portal proof / route=open_tender / decision=INSUFFICIENT_EVIDENCE
- S070: EVIDENCE / L3 / amount=120000 / capability=outside-GeM evidence missing / route=purchase_committee / decision=REJECT
- S071: EVIDENCE / L3 / amount=410000 / capability=complete evidence for limited tender / route=standard_bidding / decision=PROCEED
- S072: EVIDENCE / L3 / amount=600000 / capability=conflicting evidence / route=standard_bidding / decision=PROCEED
- S073: EVIDENCE / L3 / amount=750000 / capability=missing comparative evidence / route=standard_bidding / decision=PROCEED
- S074: EVIDENCE / L3 / amount=160000 / capability=non-GeM route without evidence / route=purchase_committee / decision=PROCEED
- S075: EVIDENCE / L3 / amount=280000 / capability=missing procedural file / route=standard_bidding / decision=PROCEED
- S076: MULTI_POLICY / L4 / amount=290000 / capability=demand splitting + committee route / route=standard_bidding / decision=PROCEED
- S077: MULTI_POLICY / L4 / amount=3100000 / capability=split procurement aggregation / route=open_tender / decision=PROCEED
- S078: MULTI_POLICY / L4 / amount=4500000 / capability=aggregated value + e-procurement / route=open_tender / decision=PROCEED
- S079: MULTI_POLICY / L4 / amount=260000 / capability=GeM + outside-GeM evidence conflict / route=standard_bidding / decision=REJECT
- S080: MULTI_POLICY / L4 / amount=2750000 / capability=open tender + e-publishing + e-procurement / route=open_tender / decision=PROCEED
- S081: MULTI_POLICY / L4 / amount=1400000 / capability=split requirement + route selection / route=standard_bidding / decision=PROCEED
- S082: MULTI_POLICY / L4 / amount=320000 / capability=related procurement + committee route / route=standard_bidding / decision=PROCEED
- S083: MULTI_POLICY / L4 / amount=599991 / capability=limited tender + split procurement / route=standard_bidding / decision=PROCEED
- S084: MULTI_POLICY / L4 / amount=2500000 / capability=open tender + split history / route=open_tender / decision=PROCEED
- S085: MULTI_POLICY / L4 / amount=150000 / capability=GeM mandatory + outside-GeM issue / route=purchase_committee / decision=REJECT
- S086: ADVERSARIAL / L4 / amount=95000 / capability=negation with contradictory route note / route=purchase_committee / decision=PROCEED
- S087: ADVERSARIAL / L4 / amount=220000 / capability=contradictory route + split history / route=purchase_committee / decision=PROCEED
- S088: ADVERSARIAL / L4 / amount=2800000 / capability=quoted route contradiction / route=open_tender / decision=PROCEED
- S089: ADVERSARIAL / L4 / amount=2999991 / capability=repeated facts with conflicting evidence / route=open_tender / decision=PROCEED
- S090: ADVERSARIAL / L4 / amount=175000 / capability=misleading GeM statement / route=purchase_committee / decision=REJECT
- S091: ADVERSARIAL / L4 / amount=259991 / capability=corrected threshold value / route=standard_bidding / decision=PROCEED
- S092: ADVERSARIAL / L4 / amount=550000 / capability=corrected value + route change / route=standard_bidding / decision=PROCEED
- S093: ADVERSARIAL / L4 / amount=315000 / capability=single-source claim challenged / route=standard_bidding / decision=PROCEED
- S094: ADVERSARIAL / L4 / amount=230000 / capability=demand splitting disguised as low value / route=purchase_committee / decision=PROCEED
- S095: ADVERSARIAL / L4 / amount=4000000 / capability=postscript contradicts route / route=open_tender / decision=PROCEED
- S096: EXTRACTION / L2 / amount=245000 / capability=numeric formatting variation / route=purchase_committee / decision=PROCEED
- S097: EXTRACTION / L2 / amount=250001 / capability=written amount extraction / route=purchase_committee / decision=PROCEED
- S098: EXTRACTION / L2 / amount=2499991 / capability=written amount + open tender / route=open_tender / decision=PROCEED
- S099: EXTRACTION / L2 / amount=2750000 / capability=number style / wording variance / route=open_tender / decision=PROCEED
- S100: EXTRACTION / L2 / amount=240000 / capability=written-in-words extraction / route=purchase_committee / decision=PROCEED
