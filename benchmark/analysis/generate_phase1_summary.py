#!/usr/bin/env python3
import json,collections,os,sys
mfile='benchmark/analysis/phase1_mapping.json'
if not os.path.exists(mfile):
    print('ERROR: mapping missing at',mfile,file=sys.stderr); sys.exit(1)
with open(mfile) as f:
    rows=json.load(f)
N=len(rows)
if N!=30:
    print('ERROR: mapping contains',N,'scenarios (expected 30)',file=sys.stderr); sys.exit(1)
# Basic counts
route_correct=sum(1 for r in rows if r.get('route_match'))
decision_correct=sum(1 for r in rows if r.get('decision_match'))
both_correct=sum(1 for r in rows if r.get('route_match') and r.get('decision_match'))
incorrect=[r for r in rows if not (r.get('route_match') and r.get('decision_match'))]
incorrect_ids=[r['scenario_id'] for r in incorrect]
# failure distributions among incorrect scenarios by gold_route
routes_of_interest=['purchase_committee','limited_tender','single_tender','direct_purchase']
route_dist={rt:[] for rt in routes_of_interest}
for r in incorrect:
    g=r.get('gold_route')
    if g in route_dist:
        route_dist[g].append(r['scenario_id'])
# route/decision mismatches
route_mismatch=[r['scenario_id'] for r in incorrect if not r.get('route_match')]
decision_mismatch=[r['scenario_id'] for r in incorrect if not r.get('decision_match')]
# policy/evidence failure: any policy_results entry with status in FAIL or REVIEW_REQUIRED
policy_evidence_failure=[]
for r in incorrect:
    ar=r.get('audit_record')
    if not ar:
        continue
    prs=ar.get('policy_results',[])
    for pr in prs:
        st=pr.get('status')
        if st in ('FAIL','REVIEW_REQUIRED'):
            policy_evidence_failure.append(r['scenario_id'])
            break
policy_evidence_failure=sorted(set(policy_evidence_failure))
# Root-cause categories (evidence-backed)
categories={}
# 1. audit_trace_missing
cats_audit_missing=[r['scenario_id'] for r in rows if not r.get('audit_trace_found')]
if cats_audit_missing:
    categories['audit_trace_missing']={'count':len(cats_audit_missing),'pct':len(cats_audit_missing)/30.0,'ids':cats_audit_missing}
# 2. missing_required_evidence (any policy_results.evidence_status has 'MISSING')
cats_missing_evidence=[]
for r in rows:
    ar=r.get('audit_record')
    if not ar:
        continue
    for pr in ar.get('policy_results',[]):
        ev=pr.get('evidence_status',{})
        if any(v=='MISSING' for v in ev.values()):
            cats_missing_evidence.append(r['scenario_id'])
            break
cats_missing_evidence=sorted(set(cats_missing_evidence))
if cats_missing_evidence:
    categories['missing_required_evidence']={'count':len(cats_missing_evidence),'pct':len(cats_missing_evidence)/30.0,'ids':cats_missing_evidence}
# 3. policy_hard_failures (validation_results severity hard and status FAIL)
cats_policy_hard=[]
for r in rows:
    ar=r.get('audit_record')
    if not ar:
        continue
    for vr in ar.get('validation_results',[]):
        if vr.get('severity')=='hard' and vr.get('status')=='FAIL':
            cats_policy_hard.append(r['scenario_id'])
            break
cats_policy_hard=sorted(set(cats_policy_hard))
if cats_policy_hard:
    categories['policy_hard_failures']={'count':len(cats_policy_hard),'pct':len(cats_policy_hard)/30.0,'ids':cats_policy_hard}
# 4. procurement_route_conflict: audit_record.procurement_route exists and != predicted_route
cats_proc_route_conflict=[]
for r in rows:
    ar=r.get('audit_record')
    if not ar:
        continue
    ar_route=ar.get('procurement_route')
    if ar_route and ar_route!=r.get('predicted_route'):
        cats_proc_route_conflict.append(r['scenario_id'])
cats_proc_route_conflict=sorted(set(cats_proc_route_conflict))
if cats_proc_route_conflict:
    categories['procurement_route_conflict']={'count':len(cats_proc_route_conflict),'pct':len(cats_proc_route_conflict)/30.0,'ids':cats_proc_route_conflict}
# 5. decision_conflict: audit_record.final_decision exists and != predicted_decision
cats_decision_conflict=[]
for r in rows:
    ar=r.get('audit_record')
    if not ar:
        continue
    fd=ar.get('final_decision') or (ar.get('decision_payload') or {}).get('decision')
    if fd and fd!=r.get('predicted_decision'):
        cats_decision_conflict.append(r['scenario_id'])
cats_decision_conflict=sorted(set(cats_decision_conflict))
if cats_decision_conflict:
    categories['decision_conflict_with_audit']={'count':len(cats_decision_conflict),'pct':len(cats_decision_conflict)/30.0,'ids':cats_decision_conflict}
# Prepare summary object
summary={
    'total_scenarios':N,
    'route_correct_count':route_correct,
    'route_accuracy':route_correct/N,
    'decision_correct_count':decision_correct,
    'decision_accuracy':decision_correct/N,
    'both_correct_count':both_correct,
    'both_accuracy':both_correct/N,
    'incorrect_scenario_ids':incorrect_ids,
    'failure_distribution':{
        'by_gold_route':{rt: {'count':len(route_dist[rt]), 'ids':route_dist[rt]} for rt in route_dist},
        'route_mismatch_count':len(route_mismatch),'route_mismatch_ids':route_mismatch,
        'decision_mismatch_count':len(decision_mismatch),'decision_mismatch_ids':decision_mismatch,
        'policy_evidence_failure_count':len(policy_evidence_failure),'policy_evidence_failure_ids':policy_evidence_failure
    },
    'root_cause_categories':categories
}
# Accuracy Improvement Analysis for major clusters: choose clusters with count>=1 from categories or by_gold_route
clusters=[]
# purchase_committee cluster: incorrect scenarios where gold_route==purchase_committee
pc_ids=[r['scenario_id'] for r in incorrect if r.get('gold_route')=='purchase_committee']
if pc_ids:
    correct_in_cluster=sum(1 for r in rows if r['scenario_id'] in pc_ids and r.get('route_match') and r.get('decision_match'))
    cluster={'name':'purchase_committee_misroute','scenario_ids':pc_ids,'size':len(pc_ids),'current_accuracy': correct_in_cluster/len(pc_ids),'failure_pattern':'gold=purchase_committee but predicted_route!=purchase_committee (often direct_purchase)','evidence':{ 'audit_extracted_purchase_committee_present': [r['scenario_id'] for r in rows if r['scenario_id'] in pc_ids and r.get('audit_record') and (r['audit_record'].get('extracted_facts') or {}).get('purchase_committee_formed',{}).get('value')==True ] }}
    clusters.append(cluster)
# limited_tender cluster
lt_ids=[r['scenario_id'] for r in incorrect if r.get('gold_route')=='limited_tender']
if lt_ids:
    correct_in_cluster=sum(1 for r in rows if r['scenario_id'] in lt_ids and r.get('route_match') and r.get('decision_match'))
    cluster={'name':'limited_tender','scenario_ids':lt_ids,'size':len(lt_ids),'current_accuracy': correct_in_cluster/len(lt_ids),'failure_pattern':'gold=limited_tender but predicted route/decision mismatch','evidence':{}}
    clusters.append(cluster)
# single_tender cluster
st_ids=[r['scenario_id'] for r in incorrect if r.get('gold_route')=='single_tender']
if st_ids:
    correct_in_cluster=sum(1 for r in rows if r['scenario_id'] in st_ids and r.get('route_match') and r.get('decision_match'))
    cluster={'name':'single_tender','scenario_ids':st_ids,'size':len(st_ids),'current_accuracy': correct_in_cluster/len(st_ids),'failure_pattern':'gold=single_tender but predicted mismatch','evidence':{}}
    clusters.append(cluster)
# direct_purchase cluster where gold==direct_purchase
dp_ids=[r['scenario_id'] for r in incorrect if r.get('gold_route')=='direct_purchase']
if dp_ids:
    correct_in_cluster=sum(1 for r in rows if r['scenario_id'] in dp_ids and r.get('route_match') and r.get('decision_match'))
    cluster={'name':'direct_purchase','scenario_ids':dp_ids,'size':len(dp_ids),'current_accuracy': correct_in_cluster/len(dp_ids),'failure_pattern':'gold=direct_purchase but predicted mismatch','evidence':{}}
    clusters.append(cluster)
# For each cluster, provide conservative judgments (use evidence fields when possible)
for c in clusters:
    ids=c['scenario_ids']
    impl_issues=[]
    evidence_issues=[]
    gold_issues=[]
    for sid in ids:
        r=[x for x in rows if x['scenario_id']==sid][0]
        ar=r.get('audit_record')
        if ar:
            # if audit shows many MISSING evidence fields -> evidence issue
            miss=False
            for pr in ar.get('policy_results',[]):
                ev=pr.get('evidence_status',{})
                if any(v=='MISSING' for v in ev.values()):
                    miss=True
                    break
            if miss:
                evidence_issues.append(sid)
            # if audit's computed procurement_route equals gold_route but predicted differs -> possible model/implementation mismatch
            if ar.get('procurement_route') and ar.get('procurement_route')==r.get('gold_route') and r.get('predicted_route')!=r.get('gold_route'):
                impl_issues.append(sid)
            # if audit final decision equals predicted but differs from gold -> possible gold/benchmark semantic issue
            fd=ar.get('final_decision') or (ar.get('decision_payload') or {}).get('decision')
            if fd and fd==r.get('predicted_decision') and fd!=r.get('gold_decision'):
                gold_issues.append(sid)
    c['likely_implementation_component']='not-determinable'
    if impl_issues:
        c['likely_implementation_component']='interaction_engine or decision_controller'
    elif evidence_issues:
        c['likely_implementation_component']='neural_agent (extraction)'
    c['genuine_implementation_issue']='yes' if impl_issues and not evidence_issues else ('no' if evidence_issues and not impl_issues else 'not-determinable')
    c['evidence_issue']='yes' if evidence_issues else 'no'
    c['benchmark_gold_issue']='yes' if gold_issues else 'no'
    c['general_fix_possible']='yes' if evidence_issues and not impl_issues else 'not-determinable'
    c['risk_of_overfitting']='low' if c['general_fix_possible']=='yes' else 'medium'
# Final accuracy figures
A_current_decision_accuracy=decision_correct/N
# B/C/D not determinable per instruction
summary['accuracy_improvement_analysis']={
    'clusters':clusters,
    'A_current_measured_decision_accuracy':A_current_decision_accuracy,
    'B_if_only_route_errors_corrected':'not determinable without implementing and rerunning the benchmark',
    'C_if_only_evidence_extraction_errors_corrected':'not determinable without implementing and rerunning the benchmark',
    'D_if_all_genuine_implementation_errors_corrected':'not determinable without implementing and rerunning the benchmark'
}
# write summary
outp='benchmark/analysis/phase1_summary.json'
with open(outp,'w') as f:
    json.dump(summary,f,indent=2)
print('WROTE',outp)
print(json.dumps(summary,indent=2))
