import json
from pathlib import Path

root = Path(__file__).resolve().parents[2]
report_path = root / 'benchmark' / 'analysis' / 'context_override_report.json'
report = json.loads(report_path.read_text(encoding='utf-8'))

changed_route_correct = []
changed_decision_correct = []
became_incorrect = []

per_scenario = []

for r in report:
    sid = r['scenario_id']
    ctx = r.get('context') or {}
    ctx_keys = list(ctx.keys())
    # detect risky keys
    has_procurement_route = 'procurement_route' in ctx
    has_final_decision = 'final_decision' in ctx or 'finalDecision' in ctx

    route_before = (r.get('route_before') or '').lower() if r.get('route_before') else ''
    route_after = (r.get('route_after') or '').lower() if r.get('route_after') else ''
    gold_route = (r.get('gold_route') or '').lower()

    decision_before = r.get('decision_before')
    decision_after = r.get('decision_after')
    gold_decision = r.get('gold_decision')

    route_before_correct = (route_before == gold_route)
    route_after_correct = (route_after == gold_route)
    decision_before_correct = (decision_before == gold_decision)
    decision_after_correct = (decision_after == gold_decision)

    if (not route_before_correct) and route_after_correct:
        changed_route_correct.append(sid)
    if (not decision_before_correct) and decision_after_correct:
        changed_decision_correct.append(sid)
    if decision_before_correct and (not decision_after_correct):
        became_incorrect.append(sid)

    # identify which context fields differ from neural extraction before
    extraction_before = r.get('extraction_before') or {}
    extraction_after = r.get('extraction_after') or {}

    # flatten top-level keys we care about
    changed_fields = []
    for k in ctx_keys:
        before_val = extraction_before.get(k)
        after_val = extraction_after.get(k)
        if before_val != after_val:
            changed_fields.append(k)

    per_scenario.append({
        'scenario_id': sid,
        'context_keys': ctx_keys,
        'has_procurement_route': has_procurement_route,
        'has_final_decision': has_final_decision,
        'changed_fields': changed_fields,
        'route_before': route_before,
        'route_after': route_after,
        'route_before_correct': route_before_correct,
        'route_after_correct': route_after_correct,
        'decision_before': decision_before,
        'decision_after': decision_after,
        'decision_before_correct': decision_before_correct,
        'decision_after_correct': decision_after_correct,
        'gold_route': gold_route,
        'gold_decision': gold_decision,
    })

summary = {
    'total_scenarios': len(report),
    'changed_route_correct': changed_route_correct,
    'changed_decision_correct': changed_decision_correct,
    'became_incorrect': became_incorrect,
    'per_scenario': per_scenario,
}

out_path = root / 'benchmark' / 'analysis' / 'context_override_summary.json'
out_path.write_text(json.dumps(summary, indent=2), encoding='utf-8')
print('WROTE', out_path)
