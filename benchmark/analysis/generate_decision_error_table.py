import json,csv
from pathlib import Path
tr = json.load(open('benchmark/analysis/forensic_traces.json'))
out = Path('benchmark/analysis/phase1_decision_errors_table.csv')
rows = []
for t in tr:
    sid = t['scenario']
    gold_route = t['gold'].get('procurement_route')
    pred_route = t['governor'].get('procurement_route')
    gold_dec = t['gold'].get('final_decision')
    pred_dec = t['decision'].get('legacy_decision')
    if gold_route != pred_route:
        first_div = 'route_selection'
        likely = 'InteractionEngine'
        root = f'route mismatch: gold {gold_route} != pred {pred_route}'
    else:
        gold_p = t['gold'].get('policy_statuses', {})
        gov_p = {pr['policy_id']: pr.get('status') for pr in t['governor'].get('policy_results', [])}
        diff_policy = None
        for pid, gstat in gold_p.items():
            pstat = gov_p.get(pid)
            if pstat != gstat:
                diff_policy = pid
                break
        if diff_policy:
            first_div = 'policy_evaluation'
            likely = 'PolicyEngine/Evidence'
            root = f'policy {diff_policy} status mismatch: gold {gold_p.get(diff_policy)} vs pred {gov_p.get(diff_policy)}'
        else:
            if gold_dec != pred_dec:
                first_div = 'decision_mapping'
                likely = 'DecisionController'
                root = f'decision mismatch: gold {gold_dec} vs pred {pred_dec}'
            else:
                first_div = 'unknown'
                likely = 'unknown'
                root = 'no divergence found'
    rows.append((sid,gold_route,pred_route,gold_dec,pred_dec,first_div,likely,root))

with out.open('w',newline='') as f:
    w=csv.writer(f)
    w.writerow(['Scenario','Gold route','Pred route','Gold decision','Pred decision','First divergence','Likely component','Root cause'])
    w.writerows(rows)
print('WROTE',out)
