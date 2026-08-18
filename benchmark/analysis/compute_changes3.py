import json
from pathlib import Path
ROOT=Path('/Users/kaloha/Desktop/Hybrid Neuro-Symbolic Multi-Agent framework for Auditable Autonomous Governance')
phase1=json.load(open(ROOT / 'benchmark' / 'analysis' / 'phase1_summary.json'))
baseline_incorrect=set(phase1.get('incorrect_scenario_ids',[]))
cur_rows=json.load(open(ROOT / 'benchmark' / 'results' / 'neuro_symbolic_results.json'))
ns_entries=[r for r in cur_rows if r.get('explanation')!='baseline prediction']
cur_pred={r['scenario_id']:r['predicted_decision'] for r in ns_entries}
now_incorrect=set()
for sid,pred in cur_pred.items():
    gold=json.load(open(ROOT / 'benchmark' / 'gold' / f'{sid}.json'))
    if pred!=gold['ground_truth']['final_decision']:
        now_incorrect.add(sid)

changed_to_correct=sorted(list(baseline_incorrect - now_incorrect))
changed_to_incorrect=sorted(list(now_incorrect - baseline_incorrect))
still_incorrect=sorted(list(baseline_incorrect & now_incorrect))
print('baseline_incorrect_count',len(baseline_incorrect))
print('now_incorrect_count',len(now_incorrect))
print('changed_to_correct',changed_to_correct)
print('changed_to_incorrect',changed_to_incorrect)
print('still_incorrect',still_incorrect)
print('now_correct_count',30-len(now_incorrect))
open(ROOT / 'benchmark' / 'analysis' / 'decision_change_summary_after_fix2_v3.json','w').write(json.dumps({'changed_to_correct':changed_to_correct,'changed_to_incorrect':changed_to_incorrect,'still_incorrect':still_incorrect},indent=2))
print('Wrote decision_change_summary_after_fix2_v3.json')
