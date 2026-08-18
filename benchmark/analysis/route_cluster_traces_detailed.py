import json
from pathlib import Path
from pipeline import GovernancePipeline

root = Path(__file__).resolve().parents[2]
inputs_dir = root / 'benchmark' / 'inputs'

target = ['S044','S054','S064','S074','S084','S094']
pipe = GovernancePipeline()

out = []
for sid in target:
    scenario = json.loads((inputs_dir / f'{sid}.json').read_text(encoding='utf-8'))
    req = scenario['input']['request_text']
    neural_raw = pipe.neural.process(req)
    # call governor evaluate to get facts_used etc
    gov_out = pipe.governor.evaluate(neural_raw.get('extraction', neural_raw), evidence=scenario.get('evidence'))
    # decision via pipeline
    full = pipe.run(req, evidence=scenario.get('evidence'))
    decision = full['decision']
    trace = {
        'scenario': sid,
        'raw_request': req,
        'neural_raw': neural_raw,
        'extracted_facts': neural_raw.get('extraction', neural_raw),
        'interaction_facts_used': gov_out.get('facts_used') if gov_out else None,
        'explicit_route_signal': None,
        'thresholds': pipe.governor._interaction.engine.thresholds if hasattr(pipe.governor._interaction, 'engine') else None,
        'selected_route': gov_out.get('procurement_route') if gov_out else None,
        'policy_results': gov_out.get('policy_results') if gov_out else None,
        'final_decision': decision.get('decision') if decision else None,
        'gold_route': json.loads((root / 'benchmark' / 'gold' / f'{sid}.json').read_text(encoding='utf-8'))['ground_truth']['procurement_route'],
        'gold_decision': json.loads((root / 'benchmark' / 'gold' / f'{sid}.json').read_text(encoding='utf-8'))['ground_truth']['final_decision'],
    }
    # find explicit route in extraction
    ex = neural_raw.get('extraction', neural_raw)
    route_val = None
    if isinstance(ex.get('facts'), dict) and 'procurement_route' in ex['facts']:
        fr = ex['facts']['procurement_route']
        if isinstance(fr, dict) and 'value' in fr:
            route_val = fr['value']
        else:
            route_val = fr
    elif 'procurement_route' in ex:
        route_val = ex['procurement_route']
    trace['explicit_route_signal'] = route_val
    out.append(trace)

(out_path := root / 'benchmark' / 'analysis' / 'route_cluster_traces_detailed.json').write_text(json.dumps(out, indent=2), encoding='utf-8')
print('WROTE', out_path)
