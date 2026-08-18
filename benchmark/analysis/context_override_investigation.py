import json
from pathlib import Path
from pipeline import GovernancePipeline

root = Path(__file__).resolve().parents[2]
inputs_dir = root / 'benchmark' / 'inputs'
gold_dir = root / 'benchmark' / 'gold'

pairs = []
for inp_path in sorted(inputs_dir.glob('S*.json')):
    sid = inp_path.stem
    scenario = json.loads(inp_path.read_text(encoding='utf-8'))
    if scenario.get('metadata', {}).get('split') == 'test':
        gold = json.loads((gold_dir / f'{sid}.json').read_text(encoding='utf-8'))
        pairs.append((scenario, gold))

pipe = GovernancePipeline()
report = []

for scenario, gold in pairs:
    sid = scenario['scenario_id']
    request = scenario['input']['request_text']
    ctx = scenario.get('context') or {}

    # raw neural extraction (before any pipeline merge)
    neural_raw = pipe.neural.process(request)

    # run without context
    out_no_ctx = pipe.run(request, evidence=scenario.get('evidence'), context=None)
    gov_no = out_no_ctx['governor']
    dec_no = out_no_ctx['decision']

    # run with context
    out_with_ctx = pipe.run(request, evidence=scenario.get('evidence'), context=ctx)
    gov_with = out_with_ctx['governor']
    dec_with = out_with_ctx['decision']

    # effective extraction after override
    extraction_after = out_with_ctx['neural'].get('extraction', {})
    extraction_before = out_no_ctx['neural'].get('extraction', {})

    entry = {
        'scenario_id': sid,
        'context': ctx,
        'neural_raw': neural_raw,
        'extraction_before': extraction_before,
        'extraction_after': extraction_after,
        'route_before': dec_no.get('procurement_route') or gov_no.get('procurement_route'),
        'route_after': dec_with.get('procurement_route') or gov_with.get('procurement_route'),
        'decision_before': dec_no.get('decision'),
        'decision_after': dec_with.get('decision'),
        'gold_route': gold['ground_truth']['procurement_route'],
        'gold_decision': gold['ground_truth']['final_decision'],
    }
    report.append(entry)

out_path = root / 'benchmark' / 'analysis' / 'context_override_report.json'
out_path.write_text(json.dumps(report, indent=2), encoding='utf-8')
print('WROTE', out_path)
