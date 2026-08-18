from pipeline import GovernancePipeline
from policy.engine.policy_engine import PolicyEngine
import json

# Run through pipeline for S036
pipeline = GovernancePipeline()

with open("benchmark/inputs/S036.json") as f:
    scenario = json.load(f)

request_text = scenario["input"]["request_text"]
context = scenario["context"]
evidence = scenario["evidence"]

result = pipeline.run(request_text, context=context, evidence=evidence)
neural_out = result.get("neural", {})
extraction = neural_out.get("extraction", {})
facts = extraction.get("facts", {})

print("S036 EXTRACTION ANALYSIS")
print("="*70)

print("\nExtracted facts relevant to P009:")
print(f"  amount: {facts.get('amount', {}).get('value')}")
print(f"  tender_mode: {facts.get('tender_mode', {}).get('value')}")
print(f"  e_publish_done: {facts.get('e_publish_done', {}).get('value')}")
print(f"  procurement_route: {facts.get('procurement_route', {}).get('value')}")

print("\nPolicy evaluations:")
gov_out = result.get("governor", {})
policy_results = gov_out.get("policy_results", [])

p009_result = next((r for r in policy_results if r.get("policy_id") == "P009"), None)
if p009_result:
    print(f"\nP009 Status: {p009_result.get('status')}")
    print(f"  Trigger conditions: {p009_result.get('trigger_conditions')}")
    print(f"  Conditions met: {p009_result.get('conditions_met')}")
else:
    print("\nP009: NOT IN RESULTS")

# Also check policy engine directly
print("\n" + "="*70)
print("DIRECT POLICY ENGINE EVALUATION")
print("="*70)

engine = PolicyEngine()

# Without tender_mode
facts_without_tm = {k: v for k, v in facts.items() if k != "tender_mode"}
facts_without_tm["tender_mode"] = {"value": None}

result_without = engine.evaluate_one("P009", facts_without_tm, domain="procurement")
print(f"\nP009 without tender_mode (or UNKNOWN):")
print(f"  Status: {result_without['status']}")

# With tender_mode
facts_with_tm = {k: v for k, v in facts.items()}

result_with = engine.evaluate_one("P009", facts_with_tm, domain="procurement")
print(f"\nP009 with tender_mode=open:")
print(f"  Status: {result_with['status']}")
