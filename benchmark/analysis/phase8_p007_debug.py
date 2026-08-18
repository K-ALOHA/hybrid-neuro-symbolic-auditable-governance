import json
from pathlib import Path
from policy.engine.policy_engine import PolicyEngine

root = Path(__file__).resolve().parents[2]

# Get P007 policy
engine = PolicyEngine()
p007 = None
for policy in engine.policies:
    if policy['policy_id'] == 'P007':
        p007 = policy
        break

print('=== P007 Policy Definition ===')
print(f'Policy ID: {p007["policy_id"]}')
print(f'Available keys: {list(p007.keys())}')
print(f'Polarity: {p007.get("polarity", "violation")}')
print()

print('Trigger Conditions:')
if isinstance(p007['trigger_conditions'], list):
    for i, cond in enumerate(p007['trigger_conditions']):
        print(f'  Condition {i}: {cond}')
else:
    for key, val in p007['trigger_conditions'].items():
        print(f'  {key}: {val}')
print()

print('Required facts:', p007.get('required_facts'))
print('Required evidence:', p007.get('required_evidence'))
print()

# Now test trigger evaluation for S049
facts = {
    'amount': {'value': 180000, 'confidence': 0.85},
    'tender_mode': {'value': 'limited', 'confidence': 0.75},
    'bidder_count': {'value': 3, 'confidence': 0.8}
}

results = engine.evaluate_all(facts, [], domain='procurement', policy_ids=['P007'])
print('=== P007 Evaluation for S049 ===')
if results:
    result = results[0]
    print(f'Status: {result["status"]}')
    print(f'Trigger: {result.get("trigger_result")}')
    print(f'Missing facts: {result.get("missing_facts")}')
    print(f'Evidence status: {result.get("evidence_status", {})}')
    print(f'Explanation: {result.get("explanation")}')
