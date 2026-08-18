import json
from pathlib import Path
from pipeline import GovernancePipeline

root = Path(__file__).resolve().parents[2]
inputs_dir = root / 'benchmark' / 'inputs'
gold_dir = root / 'benchmark' / 'gold'

# Trace S049 end-to-end
sid = 'S049'
scenario = json.loads((inputs_dir / f'{sid}.json').read_text(encoding='utf-8'))
gold = json.loads((gold_dir / f'{sid}.json').read_text(encoding='utf-8'))

request = scenario['input']['request_text']
print(f'=== Tracing {sid} ===')
print(f'Request: {request}')
print(f'Gold decision: {gold["ground_truth"]["final_decision"]}')
print(f'Gold route: {gold["ground_truth"]["procurement_route"]}')
print()

# Run through pipeline
pipe = GovernancePipeline()
neural_out = pipe.neural.process(request)
print('NEURAL EXTRACTION:')
print(f'  Amount: {neural_out["extraction"]["amount"]}')
print(f'  Route: {neural_out["extraction"].get("facts", {}).get("procurement_route", {}).get("value")}')
print(f'  Tender mode: {neural_out["extraction"].get("facts", {}).get("tender_mode", {}).get("value")}')
print(f'  Bidder count: {neural_out["extraction"].get("facts", {}).get("bidder_count", {}).get("value")}')
print()

# Governor evaluation
gov_out = pipe.governor.evaluate(neural_out.get('extraction', neural_out), evidence=scenario.get('evidence'))
print('GOVERNOR/POLICY EVALUATION:')
print(f'  Selected route: {gov_out.get("procurement_route")}')
print(f'  Policy results:')
for pr in gov_out.get('policy_results', []):
    print(f'    {pr["policy_id"]}: {pr["status"]}')
    if pr.get('missing_facts'):
        print(f'      Missing facts: {pr["missing_facts"]}')
    if pr.get('evidence_status'):
        print(f'      Evidence status: {pr["evidence_status"]}')
print()

# Decision
full = pipe.run(request, evidence=scenario.get('evidence'))
decision = full['decision']
print('FINAL DECISION:')
print(f'  Decision: {decision.get("decision")}')
print(f'  Route: {decision.get("procurement_route")}')
print(f'  Explanation: {decision.get("explanation")}')
