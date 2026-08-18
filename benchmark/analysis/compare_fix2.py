import json
from pipeline import GovernancePipeline
from pathlib import Path

root = Path(__file__).resolve().parent.parent.parent

phase1 = json.load(open(root / 'benchmark' / 'analysis' / 'phase1_summary.json'))
baseline_incorrect = set(phase1.get('decision_mismatch_ids', []))

cur_rows = json.load(open(root / 'benchmark' / 'results' / 'neuro_symbolic_results.json'))
ns_entries = [r for r in cur_rows if r.get('explanation') != 'baseline prediction']
cur_pred = {r['scenario_id']: r['predicted_decision'] for r in ns_entries}

gold_dir = root / 'benchmark' / 'gold'
changed_to_correct = []
changed_to_incorrect = []
still_incorrect = []
now_incorrect = []
now_correct = []

for sid, pred in cur_pred.items():
    gold = json.load(open(gold_dir / f"{sid}.json"))
    gold_dec = gold['ground_truth']['final_decision']
    if pred == gold_dec:
        now_correct.append(sid)
    else:
        now_incorrect.append(sid)
    if sid in baseline_incorrect and sid not in now_incorrect:
        changed_to_correct.append(sid)
    if sid not in baseline_incorrect and sid in now_incorrect:
        changed_to_incorrect.append(sid)
    if sid in baseline_incorrect and sid in now_incorrect:
        still_incorrect.append(sid)

out = {
    'changed_to_correct': sorted(changed_to_correct),
    'changed_to_incorrect': sorted(changed_to_incorrect),
    'still_incorrect': sorted(still_incorrect),
    'now_correct_count': len(now_correct),
    'now_incorrect_count': len(now_incorrect),
}
open(root / 'benchmark' / 'analysis' / 'decision_change_summary_after_fix2.json', 'w').write(json.dumps(out, indent=2))
print('Wrote benchmark/analysis/decision_change_summary_after_fix2.json')

# Detailed traces for P002 scenarios
pids = ['S024', 'S034', 'S104', 'S114']
forensic = json.load(open(root / 'benchmark' / 'analysis' / 'forensic_traces.json'))
for_map = {d['scenario']: d for d in forensic}
pipe = GovernancePipeline()
details = {}
for sid in pids:
    before = for_map.get(sid)
    scenario = json.load(open(root / 'benchmark' / 'inputs' / f'{sid}.json'))
    req = scenario['input']['request_text']
    out = pipe.run(req, evidence=scenario.get('evidence'))
    gov = out['governor']
    dec = out['decision']
    before_p002_status = None
    before_route = None
    before_facts = None
    before_decision = None
    if before:
        bgov = before.get('governor') or {}
        bprs = bgov.get('policy_results', [])
        before_p002_status = None
        for p in bprs:
            if p.get('policy_id') == 'P002':
                before_p002_status = p.get('status')
        before_route = bgov.get('procurement_route') or (before.get('neural') or {}).get('procurement_route', {}).get('value')
        before_facts = (bgov.get('policy_results') or bprs)
        before_decision = before.get('decision', {}).get('decision') if before.get('decision') else None
    after_p002_status = None
    for p in gov.get('policy_results', []):
        if p.get('policy_id') == 'P002':
            after_p002_status = p.get('status')
    after_route = gov.get('procurement_route')
    after_facts = gov.get('policy_results')
    after_decision = dec.get('decision')
    gold = json.load(open(root / 'benchmark' / 'gold' / f'{sid}.json'))
    gold_dec = gold['ground_truth']['final_decision']
    details[sid] = {
        'route_before': before_route,
        'route_after': after_route,
        'facts_before': before_facts,
        'P002_status_before': before_p002_status,
        'P002_status_after': after_p002_status,
        'final_decision_before': before_decision,
        'final_decision_after': after_decision,
        'gold_decision': gold_dec,
    }

open(root / 'benchmark' / 'analysis' / 'p002_fix2_comparison.json', 'w').write(json.dumps(details, indent=2))
print('Wrote benchmark/analysis/p002_fix2_comparison.json')
