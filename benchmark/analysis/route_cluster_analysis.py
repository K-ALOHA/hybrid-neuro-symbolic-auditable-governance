import json
from pathlib import Path

root = Path(__file__).resolve().parents[2]
trace_path = root / 'benchmark' / 'analysis' / 'route_cluster_traces_detailed.json'
traces = json.load(open(trace_path))

thresholds = traces[0]['thresholds'] if traces else {}
analysis = []

for t in traces:
    sid = t['scenario']
    raw = t['raw_request']
    amount = None
    # extract numeric amount from neural_raw
    try:
        amount = t['neural_raw'].get('extraction', t['neural_raw']).get('amount')
        if isinstance(amount, dict):
            amount = amount.get('value')
    except Exception:
        amount = None
    explicit_route = t.get('explicit_route_signal')
    direct_limit = thresholds.get('direct_purchase_limit', {}).get('value', 25000)
    pc_ceiling = thresholds.get('purchase_committee_ceiling', {}).get('value', 250000)

    # detect 'above the direct-purchase ceiling' or similar in raw text
    raw_l = raw.lower()
    has_above_phrase = 'above the direct-purchase ceiling' in raw_l or 'above the direct purchase ceiling' in raw_l or 'above the direct-purchase' in raw_l

    # determine selection logic outcome according to InteractionEngine
    # replicate key steps: if explicit route direct_purchase and amount > direct_limit -> reject explicit route
    route_preserved = True
    if explicit_route == 'direct_purchase':
        if amount is None:
            route_preserved = True
        else:
            route_preserved = not (amount > direct_limit)
    selected_route = t.get('selected_route')
    final_decision = t.get('final_decision')
    gold_route = t.get('gold_route')
    gold_decision = t.get('gold_decision')

    first_divergence = None
    # If explicit route preserved but gold different, divergence at explicit-route precedence
    if explicit_route and route_preserved and explicit_route != gold_route:
        first_divergence = 'explicit-route precedence / normalization'
    else:
        # if amount numeric compared to thresholds leads to different bucket
        if amount is not None:
            if amount <= direct_limit and gold_route == 'purchase_committee':
                first_divergence = 'threshold comparison vs textual qualifier (amount at or below limit but text claims above)'
            elif amount <= direct_limit and selected_route == 'direct_purchase' and gold_route != 'direct_purchase':
                first_divergence = 'route_selection'
        else:
            first_divergence = 'extraction (missing amount)'

    analysis.append({
        'scenario': sid,
        'raw': raw,
        'amount': amount,
        'explicit_route': explicit_route,
        'has_above_phrase': has_above_phrase,
        'direct_limit': direct_limit,
        'pc_ceiling': pc_ceiling,
        'route_preserved': route_preserved,
        'selected_route': selected_route,
        'final_decision': final_decision,
        'gold_route': gold_route,
        'gold_decision': gold_decision,
        'first_divergence': first_divergence,
    })

out = root / 'benchmark' / 'analysis' / 'route_cluster_analysis.json'
out.write_text(json.dumps(analysis, indent=2), encoding='utf-8')
print('WROTE', out)
