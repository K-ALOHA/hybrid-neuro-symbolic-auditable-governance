#!/usr/bin/env python3
import json
m=json.load(open('benchmark/analysis/phase3_decision_matrix.json'))
route_correct_but_decision_wrong=[]
route_wrong=[]
policy_disagree=[]
evidence_missing=[]
decision_mapping_diff=[]
for r in m:
    sid=r['scenario_id']
    route_ok=r['route_match']
    dec_ok=r['decision_match']
    if route_ok and (not dec_ok):
        route_correct_but_decision_wrong.append(sid)
    if not route_ok:
        route_wrong.append(sid)
    ps=r.get('policy_statuses',{})
    if any(v in ('REVIEW_REQUIRED','UNKNOWN') for v in ps.values()):
        policy_disagree.append(sid)
    ev=r.get('evidence_status',{})
    # evidence_missing: no keys or all empty dicts
    if not ev or all((v=={} or v is None) for v in ev.values()):
        evidence_missing.append(sid)
    if any(v=='REVIEW_REQUIRED' for v in ps.values()):
        if r['predicted_decision']!='ESCALATE':
            decision_mapping_diff.append(sid)
print('route_correct_but_decision_wrong',route_correct_but_decision_wrong)
print('route_wrong',route_wrong)
print('policy_disagree (any policy REVIEW_REQUIRED/UNKNOWN)',sorted(set(policy_disagree)))
print('evidence_missing (empty evidence_status)',sorted(set(evidence_missing)))
print('decision_mapping_diff',decision_mapping_diff)
