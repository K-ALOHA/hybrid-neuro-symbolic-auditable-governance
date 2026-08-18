import json
phase1=json.load(open('benchmark/analysis/phase1_summary.json'))
baseline_incorrect=set(phase1.get('decision_mismatch_ids',[]))
cur_rows=json.load(open('benchmark/results/neuro_symbolic_results.json'))
ns_entries=[r for r in cur_rows if r.get('explanation')!='baseline prediction']
cur_pred={r['scenario_id']:r['predicted_decision'] for r in ns_entries}
now_incorrect=[sid for sid,pred in cur_pred.items() if pred!=json.load(open('benchmark/gold/'+sid+'.json'))['ground_truth']['final_decision']]
print('baseline_incorrect',sorted(baseline_incorrect))
print('now_incorrect',sorted(now_incorrect))
print('baseline_count',len(baseline_incorrect),'now_count',len(now_incorrect))
print('difference baseline-now',sorted(baseline_incorrect - set(now_incorrect)))
print('difference now-baseline',sorted(set(now_incorrect)-baseline_incorrect))
