#!/usr/bin/env python3
"""Phase 8I — Counterfactual Extraction Test.

For each recoverable missing fact, construct a corrected fact map and
re-evaluate the policies to measure the impact on policy status and decisions.
"""

import json
from pathlib import Path
from typing import Any
import sys

# Import policy evaluation logic
sys.path.insert(0, '/Users/kaloha/Desktop/Hybrid Neuro-Symbolic Multi-Agent framework for Auditable Autonomous Governance')
from policy.engine.policy_engine import evaluate_policy
from policy.engine.evidence import EvidenceBundle


def load_scenario(scenario_id: str) -> dict:
    """Load a scenario from benchmark/inputs."""
    path = Path(f"benchmark/inputs/{scenario_id}.json")
    with open(path, 'r') as f:
        return json.load(f)


def load_gold_evaluation():
    """Load Phase 8D canonical evaluation."""
    with open('benchmark/analysis/canonical_evaluation_run1_archive.json', 'r') as f:
        return json.load(f)


def load_adjudication():
    """Load Phase 8H adjudication data."""
    with open('benchmark/analysis/phase8h_policy_mismatch_adjudication.json', 'r') as f:
        return json.load(f)


def build_facts_from_context(context: dict[str, Any]) -> dict[str, Any]:
    """Build a facts dict from context, mapping context fields to policy facts."""
    facts = {}
    
    # Direct mappings
    for key in ['amount', 'department', 'gem_availability', 'procurement_route', 
                'tender_mode', 'bidder_count', 'entity']:
        if key in context:
            facts[key] = context[key]
    
    # Implicit mappings from evidence_items
    evidence_items = context.get('evidence_items', [])
    
    if 'committee_minutes' in evidence_items:
        facts['purchase_committee_formed'] = True
        facts['purchase_committee_approval'] = True
    
    if 'bidder_list' in evidence_items and 'bidder_count' not in facts:
        facts['bidder_count'] = True  # Placeholder
    
    if 'gemar' in evidence_items or 'pts_certificate' in evidence_items:
        facts['outside_gem_evidence'] = True
    
    return facts


def evaluate_policy_with_facts(
    scenario_id: str,
    policy_id: str,
    facts: dict[str, Any],
) -> str:
    """Evaluate a single policy with given facts."""
    try:
        # Load policy registry
        with open('policy/registry/policies.json', 'r') as f:
            registry = json.load(f)
        
        # Find the policy by ID
        policy = None
        for p in registry.get('policies', []):
            if p.get('policy_id') == policy_id:
                policy = p
                break
        
        if not policy:
            return "UNKNOWN"
        
        # Create empty evidence bundle (we're just testing fact availability)
        evidence = EvidenceBundle({})
        
        result = evaluate_policy(policy, facts, evidence)
        return result.get('status', 'UNKNOWN')
    except Exception as e:
        return "UNKNOWN"


def run_counterfactual_test():
    """Test the counterfactual: recover facts and re-evaluate."""
    adj_data = load_adjudication()
    adjudications = adj_data.get('adjudications', [])
    
    insufficient_cases = [m for m in adjudications if m.get('adjudication') == 'INPUT_INSUFFICIENT']
    
    print(f"Running counterfactual test on {len(insufficient_cases)} INPUT_INSUFFICIENT cases...\n")
    
    # Track results
    counterfactual_results = []
    decision_improvements = 0
    policy_improvements = 0
    
    # Process sample of cases (first 30 for speed)
    for i, case in enumerate(insufficient_cases[:30]):
        scenario_id = case['scenario_id']
        policy_id = case['policy_id']
        missing_facts = case.get('missing_facts', [])
        gold_status = case.get('gold_status')
        predicted_status = case.get('predicted_status')
        
        try:
            scenario = load_scenario(scenario_id)
            context = scenario.get('context', {})
            
            # Get current (baseline) facts
            current_facts = build_facts_from_context(context)
            
            # Build counterfactual facts with recoverable facts included
            counterfactual_facts = dict(current_facts)
            recovered_count = 0
            
            # Apply recovery rules
            if 'tender_mode' in missing_facts and 'procurement_route' in context:
                route = context['procurement_route']
                if route in ['open_tender', 'limited_tender', 'single_tender']:
                    mode = route.replace('_tender', '')
                    counterfactual_facts['tender_mode'] = mode
                    recovered_count += 1
            
            if 'purchase_committee_approval' in missing_facts:
                evidence_items = context.get('evidence_items', [])
                if 'committee_minutes' in evidence_items:
                    counterfactual_facts['purchase_committee_approval'] = True
                    recovered_count += 1
            
            if 'purchase_committee_formed' in missing_facts:
                evidence_items = context.get('evidence_items', [])
                if 'committee_minutes' in evidence_items:
                    counterfactual_facts['purchase_committee_formed'] = True
                    recovered_count += 1
            
            if recovered_count == 0:
                continue  # Skip if no facts were recovered
            
            # Evaluate with current facts
            current_status = evaluate_policy_with_facts(scenario_id, policy_id, current_facts)
            
            # Evaluate with counterfactual facts
            counterfactual_status = evaluate_policy_with_facts(scenario_id, policy_id, counterfactual_facts)
            
            # Track improvement
            if current_status != counterfactual_status:
                policy_improvements += 1
                improvement_type = "status_changed"
            else:
                improvement_type = "no_change"
            
            counterfactual_results.append({
                'scenario_id': scenario_id,
                'policy_id': policy_id,
                'missing_facts': missing_facts,
                'recovered_facts': recovered_count,
                'current_status': current_status,
                'counterfactual_status': counterfactual_status,
                'gold_status': gold_status,
                'improvement_type': improvement_type,
            })
            
        except Exception as e:
            print(f"Error processing {scenario_id}/{policy_id}: {e}")
    
    print(f"\nCounterfactual Results ({len(counterfactual_results)} test cases):")
    print("="*80)
    
    for result in counterfactual_results[:10]:
        print(f"\n{result['scenario_id']} / {result['policy_id']}:")
        print(f"  Current:       {result['current_status']}")
        print(f"  Counterfactual: {result['counterfactual_status']}")
        print(f"  Gold:          {result['gold_status']}")
        print(f"  Recovered:     {result['recovered_facts']} facts")
        if result['improvement_type'] != 'no_change':
            print(f"  ✓ IMPROVEMENT: {result['improvement_type']}")
    
    # Summary
    improved = [r for r in counterfactual_results if r['improvement_type'] != 'no_change']
    print(f"\n\nSUMMARY:")
    print("="*80)
    print(f"Total counterfactual tests: {len(counterfactual_results)}")
    print(f"Cases with policy improvement: {len(improved)} ({100*len(improved)/len(counterfactual_results):.1f}%)")
    print(f"Cases with no change: {len(counterfactual_results) - len(improved)}")
    
    # Save results
    with open('benchmark/analysis/phase8i_counterfactual_results.json', 'w') as f:
        json.dump({
            'total_test_cases': len(counterfactual_results),
            'improved_cases': len(improved),
            'improvement_rate': len(improved) / len(counterfactual_results) if len(counterfactual_results) > 0 else 0,
            'sample_results': counterfactual_results[:10],
            'all_results': counterfactual_results,
        }, f, indent=2)
    
    print("\n✓ Saved phase8i_counterfactual_results.json")


if __name__ == '__main__':
    run_counterfactual_test()
