import json
from pathlib import Path
from policy.engine.interaction_engine import InteractionEngine
from policy.engine.policy_engine import PolicyEngine
from neural_agent import extract_procurement_facts

root = Path(__file__).resolve().parents[2]
inputs_dir = root / 'benchmark' / 'inputs'

# Trace S049
sid = 'S049'
scenario = json.loads((inputs_dir / f'{sid}.json').read_text(encoding='utf-8'))
request = scenario['input']['request_text']

# Extract facts directly
facts = extract_procurement_facts(request, {"amount": 180000, "department": "Unknown", "vendor": "Unknown"})

print(f'=== Direct extraction for {sid} ===')
print(f'Request: {request}')
print()
print('EXTRACTED FACTS:')
for key in ['amount', 'procurement_route', 'tender_mode', 'bidder_count']:
    val = facts.get(key)
    if isinstance(val, dict):
        print(f'  {key}: {val.get("value")} (confidence {val.get("confidence")})')
    else:
        print(f'  {key}: {val}')
print()

# Evaluate with InteractionEngine
engine = InteractionEngine(PolicyEngine())
out = engine.evaluate(facts, evidence=[], domain="procurement")

print('INTERACTION ENGINE OUTPUT:')
print(f'  Selected route: {out.get("procurement_route")}')
print(f'  Policy results: {len(out.get("policy_results", []))} policies evaluated')
for pr in out.get('policy_results', []):
    print(f'    {pr["policy_id"]}: {pr["status"]} — {pr.get("explanation", "")[:60]}')
    if pr.get('missing_facts'):
        print(f'      Missing: {pr["missing_facts"]}')
