#!/usr/bin/env python3
import json,os,re,glob
ROOT='.'
# load predictions
preds=json.load(open('benchmark/results/neuro_symbolic_results.json'))
# dedupe first occurrence per scenario
dmap={}
for e in preds:
    sid=e['scenario_id']
    if sid not in dmap:
        dmap[sid]=e
# load phase3 matrix if present
matrix=None
pmf='benchmark/analysis/phase3_decision_matrix.json'
if os.path.exists(pmf):
    matrix=json.load(open(pmf))
# find candidate P007 error scenarios: those with P007 REVIEW_REQUIRED and decision mismatch
candidates=[]
for sid,entry in dmap.items():
    prs=entry.get('predicted_policy_results',[])
    statuses={r['policy_id']:r.get('status') for r in prs}
    if statuses.get('P007')=='REVIEW_REQUIRED':
        # check decision mismatch against gold
        goldf=f'benchmark/gold/{sid}.json'
        gold_decision=None
        if os.path.exists(goldf):
            gold=json.load(open(goldf))
            gold_decision=gold.get('ground_truth',{}).get('final_decision')
        dec_pred=entry.get('predicted_decision')
        if gold_decision and dec_pred!=gold_decision:
            candidates.append(sid)
# fallback: if user specified list, ensure those included
user_reps=['S049','S059','S069','S079','S089']
for u in user_reps:
    if u not in candidates and u in dmap:
        candidates.append(u)
# ensure unique
candidates=list(dict.fromkeys(candidates))
# limit to those present in gold/inputs
candidates=[s for s in candidates if os.path.exists(f'benchmark/gold/{s}.json')]

# helper: try to extract fields from raw text
num_re=re.compile(r"(\b\d{1,3}(?:,\d{3})*\b)")
count_re=re.compile(r"(\b(\d+)\s+(?:participating\s+)?bidders\b)|(?:bidders\s*:\s*(\d+))",re.I)

results=[]
# search for any trace files in benchmark/analysis that mention scenario
trace_files=glob.glob('benchmark/analysis/*.json')
for sid in candidates:
    rec={'scenario_id':sid}
    # raw input
    inf=f'benchmark/inputs/{sid}.json'
    raw=None
    if os.path.exists(inf):
        j=json.load(open(inf))
        raw_val=j.get('request_text') or j.get('input') or j.get('text') or j.get('prompt') or j.get('request_text')
        # coerce structured input to a plain string for regex probing
        if isinstance(raw_val, dict):
            raw = raw_val.get('request_text') or raw_val.get('text') or json.dumps(raw_val)
        else:
            raw = raw_val
        rec['raw_input']=raw
    else:
        rec['raw_input']=None
    # gold
    goldf=f'benchmark/gold/{sid}.json'
    gold=None
    if os.path.exists(goldf):
        gold=json.load(open(goldf)).get('ground_truth',{})
    rec['gold_route']=gold.get('procurement_route') if gold else None
    rec['gold_decision']=gold.get('final_decision') if gold else None
    # prediction
    pred=dmap.get(sid)
    rec['predicted_route']=pred.get('predicted_route')
    rec['predicted_decision']=pred.get('predicted_decision')
    rec['predicted_policy_results']=pred.get('predicted_policy_results')
    # EvidenceBundle candidate
    rec['evidence_status_top']=pred.get('evidence_status')
    # P007 record
    p007=None
    for r in rec['predicted_policy_results']:
        if r.get('policy_id')=='P007':
            p007=r
            break
    rec['P007_required_evidence']=p007.get('required_evidence') if p007 else None
    rec['P007_status']=p007.get('status') if p007 else None
    rec['P007_missing_facts']=p007.get('missing_facts') if p007 else None
    rec['P007_evidence_status']= (p007.get('evidence_status') if p007 and p007.get('evidence_status') is not None else (pred.get('evidence_status') or {}).get('P007'))
    # attempt to locate neural extraction traces in analysis files
    rec['neural_extraction']=None
    for tf in trace_files:
        try:
            data=json.load(open(tf))
        except Exception:
            continue
        # either object with 'scenario' or 'scenario_id'
        if isinstance(data,dict):
            if data.get('scenario')==sid or data.get('scenario_id')==sid or data.get('scenario_id','')==sid:
                if 'neural_extraction' in data:
                    rec['neural_extraction']=data.get('neural_extraction')
                    break
        # if list, search
        if isinstance(data,list):
            for it in data:
                if it.get('scenario_id')==sid and 'neural_extraction' in it:
                    rec['neural_extraction']=it.get('neural_extraction')
                    break
            if rec['neural_extraction']:
                break
    # extracted candidate fields
    fields=['bidder_count','bidder_list','quotation_invitations','comparative_statement','tender_mode']
    extracted={}
    if rec['neural_extraction']:
        for f in fields:
            extracted[f]=rec['neural_extraction'].get(f)
    else:
        # check top-level evidence_status keys
        estatus=rec['evidence_status_top'] or {}
        for f in fields:
            # check any key containing f
            found=None
            for k,v in estatus.items():
                if f in k:
                    found=v
                    break
            extracted[f]=found
        # heuristic: regex on raw text
        txt=rec.get('raw_input') or ''
        m=count_re.search(txt or '')
        extracted['bidder_count_in_text']=int(m.group(2) or m.group(3)) if m else None
        extracted['quotation_in_text']= bool(re.search(r'quotation',txt or '',re.I))
        extracted['comparative_in_text']= bool(re.search(r'comparative',txt or '',re.I))
    rec['extracted_fields']=extracted
    # canonical claim names present
    evtop=rec['evidence_status_top'] or {}
    rec['evidence_claim_names']=list(evtop.keys())
    # determine first loss point heuristically
    loss=None
    # if raw text contains bidder_count but evidence lacks bidder_count -> either A or B
    if extracted.get('bidder_count_in_text') and (not extracted.get('bidder_count')):
        # if neural_extraction present but lacks bidder_count -> extraction missed -> A
        if rec['neural_extraction']:
            loss='A: NeuralAgent did not extract bidder_count from request (trace present, field missing)'
        else:
            # extraction not found in trace and no evidence -> ambiguous between A and B; mark as A/B ambiguous
            loss='A/B ambiguous: raw text contains bidder_count but no extracted nor evidence claim present'
    else:
        # if evidence_claim_name contains non-canonical (like 'bidders')
        if any('bid' in k.lower() and 'bidder' not in k.lower() for k in rec['evidence_claim_names']):
            loss='C: Evidence exists with non-canonical claim name'
        else:
            # if evidence exists but P007 still REVIEW_REQUIRED
            if evtop and evtop.get('P007')=={} or (p007 and (p007.get('status')=='REVIEW_REQUIRED')):
                loss='D/E: Evidence present but P007 evaluates REVIEW_REQUIRED (policy semantics or confidence threshold)'
            else:
                loss='Unknown - requires manual inspection'
    rec['first_loss_point']=loss
    results.append(rec)

# write output
outf='benchmark/analysis/p007_probe_output.json'
open(outf,'w').write(json.dumps({'candidates':candidates,'results':results},indent=2))
print('Wrote',outf)
