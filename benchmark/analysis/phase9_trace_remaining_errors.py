"""
Trace remaining 4 error scenarios (S064, S074, S084, S094) end-to-end.
"""
import json
from pathlib import Path
from pipeline import GovernancePipeline
from neural_agent import extract_procurement_facts
from policy.engine.interaction_engine import InteractionEngine
from policy.engine.policy_engine import PolicyEngine

root = Path(__file__).resolve().parents[2]
inputs_dir = root / 'benchmark' / 'inputs'
gold_dir = root / 'benchmark' / 'gold'

scenarios = ['S064', 'S074', 'S084', 'S094']

for sid in scenarios:
    print(f"\n{'='*80}")
    print(f"SCENARIO: {sid}")
    print(f"{'='*80}")
    
    # Load data
    input_data = json.loads((inputs_dir / f'{sid}.json').read_text(encoding='utf-8'))
    gold_data = json.loads((gold_dir / f'{sid}.json').read_text(encoding='utf-8'))
    
    request = input_data['input']['request_text']
    evidence = input_data.get('evidence', [])
    gold_truth = gold_data['ground_truth']
    
    print(f"\n1. REQUEST TEXT:\n   {request}")
    
    # Extract facts
    extraction = extract_procurement_facts(request, {
        "amount": input_data.get('context', {}).get('amount'),
        "department": input_data.get('context', {}).get('department', 'Unknown'),
        "vendor": input_data.get('context', {}).get('vendor', 'Unknown'),
    })
    
    print(f"\n2. EXTRACTED FACTS:")
    print(f"   Amount: {extraction.get('amount')}")
    print(f"   Procurement route: {extraction.get('facts', {}).get('procurement_route')}")
    print(f"   Gem availability: {extraction.get('facts', {}).get('gem_availability')}")
    print(f"   Claimed exceeds DP ceiling: {extraction.get('facts', {}).get('claimed_exceeds_direct_purchase_ceiling')}")
    
    # Get thresholds
    engine_pe = PolicyEngine()
    thresholds = engine_pe.thresholds
    print(f"\n3. POLICY THRESHOLDS:")
    print(f"   direct_purchase_limit: {thresholds.get('direct_purchase_limit', {}).get('value')}")
    print(f"   purchase_committee_ceiling: {thresholds.get('purchase_committee_ceiling', {}).get('value')}")
    print(f"   open_tender_threshold: {thresholds.get('open_tender_threshold', {}).get('value')}")
    
    # Route selection in InteractionEngine
    engine = InteractionEngine(PolicyEngine())
    engine_output = engine.evaluate(extraction, evidence=evidence, domain="procurement")
    
    print(f"\n4. SELECTED ROUTE (by policies/thresholds):")
    print(f"   Route: {engine_output.get('procurement_route')}")
    print(f"   Policy results:")
    for pr in engine_output.get('policy_results', []):
        print(f"     {pr['policy_id']}: {pr['status']}")
    
    # Final decision
    pipe = GovernancePipeline()
    full_output = pipe.run(request, evidence=evidence)
    decision = full_output['decision']
    
    print(f"\n5. PREDICTED DECISION:")
    print(f"   Route: {decision.get('procurement_route')}")
    print(f"   Decision: {decision.get('decision')}")
    print(f"   Explanation: {decision.get('explanation')}")
    
    print(f"\n6. GOLD GROUND TRUTH:")
    print(f"   Route: {gold_truth.get('procurement_route')}")
    print(f"   Decision: {gold_truth.get('final_decision')}")
    print(f"   Applicable policies: {gold_truth.get('applicable_policies')}")
    print(f"   Policy statuses: {gold_truth.get('policy_statuses')}")
    
    print(f"\n7. DISAGREEMENT ANALYSIS:")
    pred_route = decision.get('procurement_route')
    gold_route = gold_truth.get('procurement_route')
    pred_decision = decision.get('decision')
    gold_decision = gold_truth.get('final_decision')
    
    if pred_route != gold_route:
        print(f"   ROUTE MISMATCH:")
        print(f"     Predicted: {pred_route}")
        print(f"     Gold: {gold_route}")
        amt = extraction.get('amount')
        print(f"     Amount: {amt}")
        if isinstance(amt, (int, float)):
            dp_limit = thresholds.get('direct_purchase_limit', {}).get('value')
            pc_ceiling = thresholds.get('purchase_committee_ceiling', {}).get('value')
            open_threshold = thresholds.get('open_tender_threshold', {}).get('value')
            print(f"     Amount vs thresholds:")
            print(f"       - vs direct_purchase_limit ({dp_limit}): {amt} > {dp_limit} = {amt > dp_limit}")
            print(f"       - vs purchase_committee_ceiling ({pc_ceiling}): {amt} > {pc_ceiling} = {amt > pc_ceiling}")
            print(f"       - vs open_tender_threshold ({open_threshold}): {amt} >= {open_threshold} = {amt >= open_threshold}")
    
    if pred_decision != gold_decision:
        print(f"   DECISION MISMATCH:")
        print(f"     Predicted: {pred_decision}")
        print(f"     Gold: {gold_decision}")
