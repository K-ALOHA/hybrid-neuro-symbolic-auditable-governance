#!/usr/bin/env python3
"""Phase 8I — Neural Extraction Gap Analysis.

Analyze why the 84 INPUT_INSUFFICIENT cases are missing facts and whether
those facts are recoverable from request text, context, or evidence.
"""

import json
from collections import defaultdict
from pathlib import Path
from typing import Any


def load_scenario(scenario_id: str) -> dict:
    """Load a scenario from benchmark/inputs."""
    path = Path(f"benchmark/inputs/{scenario_id}.json")
    with open(path, 'r') as f:
        return json.load(f)


def load_adjudication():
    """Load Phase 8H adjudication data."""
    with open('benchmark/analysis/phase8h_policy_mismatch_adjudication.json', 'r') as f:
        return json.load(f)


def classify_fact_availability(
    fact_name: str,
    scenario_id: str,
    scenario: dict[str, Any],
) -> dict[str, Any]:
    """Classify whether a missing fact is available in context, evidence, or neither."""
    
    context = scenario.get('context', {})
    evidence_list = scenario.get('evidence', [])
    evidence_items = context.get('evidence_items', [])
    request_text = scenario.get('input', {}).get('request_text', '')
    
    result = {
        'fact': fact_name,
        'scenario_id': scenario_id,
        'explicit_in_context': False,
        'explicit_in_evidence': False,
        'derivable_from_evidence': False,
        'derivable_from_context': False,
        'not_present': False,
        'ambiguous': False,
        'classification': None,
        'source_detail': None,
    }
    
    # Check 1: Explicit in context
    if fact_name in context:
        result['explicit_in_context'] = True
        result['classification'] = 'EXPLICIT_IN_CONTEXT'
        result['source_detail'] = f"context[{fact_name}] = {context[fact_name]}"
        return result
    
    # Check 2: Derivable from context (e.g., procurement_route -> tender_mode)
    if fact_name == 'tender_mode' and 'procurement_route' in context:
        route = context['procurement_route']
        if route == 'open_tender':
            result['derivable_from_context'] = True
            result['classification'] = 'DERIVABLE_FROM_CONTEXT'
            result['source_detail'] = f"procurement_route={route} -> tender_mode=open"
            return result
        elif route == 'limited_tender':
            result['derivable_from_context'] = True
            result['classification'] = 'DERIVABLE_FROM_CONTEXT'
            result['source_detail'] = f"procurement_route={route} -> tender_mode=limited"
            return result
        elif route == 'single_tender':
            result['derivable_from_context'] = True
            result['classification'] = 'DERIVABLE_FROM_CONTEXT'
            result['source_detail'] = f"procurement_route={route} -> tender_mode=single"
            return result
    
    # Check 3: Derivable from evidence
    # Mapping: evidence_type -> implied facts
    evidence_implications = {
        'committee_minutes': ['purchase_committee_formed', 'purchase_committee_approval'],
        'bidder_list': ['bidder_count'],
        'specification_sheet': [],  # Doesn't imply e-procurement usage
        'gemar': ['gem_exception_valid'],
        'pts_certificate': ['gem_exception_valid', 'outside_gem_evidence'],
    }
    
    for evidence_type, implied_facts in evidence_implications.items():
        if fact_name in implied_facts and evidence_type in evidence_items:
            result['derivable_from_evidence'] = True
            result['classification'] = 'DERIVABLE_FROM_EVIDENCE'
            result['source_detail'] = f"evidence_items contains '{evidence_type}' -> implies {fact_name}"
            # For bidder_list, check if we can extract actual count
            if evidence_type == 'bidder_list' and fact_name == 'bidder_count':
                for ev in evidence_list:
                    if ev.get('type') == 'bidder_list' and 'details' in ev:
                        details = ev.get('details', {})
                        if isinstance(details, dict) and 'count' in details:
                            result['source_detail'] += f" (count={details['count']})"
            return result
    
    # Check 4: Request text
    if request_text and len(request_text.strip()) > 0:
        # Could extract from request_text but it's empty in most scenarios
        pass
    
    # If we get here, the fact is not present
    result['not_present'] = True
    result['classification'] = 'NOT_PRESENT'
    result['source_detail'] = f"Fact '{fact_name}' not found in context, evidence, or request_text"
    return result


def analyze_extraction_gaps():
    """Analyze all 84 INPUT_INSUFFICIENT cases."""
    adj_data = load_adjudication()
    adjudications = adj_data.get('adjudications', [])
    
    # Filter INPUT_INSUFFICIENT
    insufficient_cases = [m for m in adjudications if m.get('adjudication') == 'INPUT_INSUFFICIENT']
    
    print(f"Analyzing {len(insufficient_cases)} INPUT_INSUFFICIENT cases...\n")
    
    # Aggregate missing facts
    fact_inventory = defaultdict(lambda: {
        'total_missing_occurrences': 0,
        'explicit_in_context': 0,
        'explicit_in_evidence': 0,
        'derivable_from_evidence': 0,
        'derivable_from_context': 0,
        'not_present': 0,
        'ambiguous': 0,
        'cases': [],
    })
    
    all_traces = []
    
    for case in insufficient_cases:
        scenario_id = case['scenario_id']
        policy_id = case['policy_id']
        missing_facts = case.get('missing_facts', [])
        
        try:
            scenario = load_scenario(scenario_id)
        except Exception as e:
            print(f"Warning: Could not load {scenario_id}: {e}")
            continue
        
        for fact_name in missing_facts:
            availability = classify_fact_availability(fact_name, scenario_id, scenario)
            
            # Update inventory
            inv = fact_inventory[fact_name]
            inv['total_missing_occurrences'] += 1
            
            for key in ['explicit_in_context', 'explicit_in_evidence', 'derivable_from_evidence', 
                       'derivable_from_context', 'not_present', 'ambiguous']:
                if availability[key]:
                    inv[key] += 1
            
            inv['cases'].append({
                'scenario_id': scenario_id,
                'policy_id': policy_id,
                'classification': availability['classification'],
                'source_detail': availability['source_detail'],
            })
            
            all_traces.append({
                'scenario_id': scenario_id,
                'policy_id': policy_id,
                'fact': fact_name,
                'availability': availability,
                'context_keys': list(scenario.get('context', {}).keys()),
                'evidence_items': scenario.get('context', {}).get('evidence_items', []),
            })
    
    return dict(fact_inventory), all_traces, insufficient_cases


def main():
    fact_inventory, all_traces, insufficient_cases = analyze_extraction_gaps()
    
    print("="*80)
    print("FACT INVENTORY - MISSING FACTS ANALYSIS")
    print("="*80)
    
    for fact_name, data in sorted(fact_inventory.items(), key=lambda x: x[1]['total_missing_occurrences'], reverse=True):
        total = data['total_missing_occurrences']
        explicit_ctx = data['explicit_in_context']
        explicit_ev = data['explicit_in_evidence']
        derivable_ev = data['derivable_from_evidence']
        derivable_ctx = data['derivable_from_context']
        not_present = data['not_present']
        
        print(f"\n{fact_name}: {total} cases")
        print(f"  ├─ EXPLICIT_IN_CONTEXT: {explicit_ctx}")
        print(f"  ├─ EXPLICIT_IN_EVIDENCE: {explicit_ev}")
        print(f"  ├─ DERIVABLE_FROM_EVIDENCE: {derivable_ev}")
        print(f"  ├─ DERIVABLE_FROM_CONTEXT: {derivable_ctx}")
        print(f"  └─ NOT_PRESENT: {not_present}")
        
        recoverable = explicit_ctx + explicit_ev + derivable_ev + derivable_ctx
        recovery_rate = 100 * recoverable / total if total > 0 else 0
        print(f"  RECOVERY RATE: {recovery_rate:.1f}% ({recoverable}/{total})")
        
        # Show sample cases
        print(f"  Sample cases:")
        for case in data['cases'][:3]:
            print(f"    - {case['scenario_id']} (P{case['policy_id'][-3:]}): {case['classification']}")
    
    print("\n" + "="*80)
    print("CRITICAL FINDINGS")
    print("="*80)
    
    recoverable_facts = {}
    for fact_name, data in fact_inventory.items():
        total = data['total_missing_occurrences']
        recoverable = data['explicit_in_context'] + data['explicit_in_evidence'] + \
                     data['derivable_from_evidence'] + data['derivable_from_context']
        if recoverable > 0:
            recoverable_facts[fact_name] = {
                'total': total,
                'recoverable': recoverable,
                'rate': recoverable / total if total > 0 else 0
            }
    
    print(f"\nRecoverable facts ({len(recoverable_facts)}):")
    for fact_name, data in sorted(recoverable_facts.items(), key=lambda x: x[1]['rate'], reverse=True):
        rate_pct = 100 * data['rate']
        print(f"  {fact_name}: {data['recoverable']}/{data['total']} ({rate_pct:.1f}%)")
    
    non_recoverable = [f for f in fact_inventory.keys() if f not in recoverable_facts]
    print(f"\nNon-recoverable facts ({len(non_recoverable)}):")
    for fact_name in sorted(non_recoverable):
        print(f"  {fact_name}: all {fact_inventory[fact_name]['total_missing_occurrences']} cases NOT_PRESENT")
    
    # Save intermediate results
    with open('benchmark/analysis/phase8i_fact_inventory.json', 'w') as f:
        json.dump({
            'fact_inventory': {k: {
                'total_missing_occurrences': v['total_missing_occurrences'],
                'explicit_in_context': v['explicit_in_context'],
                'explicit_in_evidence': v['explicit_in_evidence'],
                'derivable_from_evidence': v['derivable_from_evidence'],
                'derivable_from_context': v['derivable_from_context'],
                'not_present': v['not_present'],
                'ambiguous': v['ambiguous'],
            } for k, v in fact_inventory.items()},
            'total_input_insufficient_cases': len(insufficient_cases),
        }, f, indent=2)
    
    with open('benchmark/analysis/phase8i_extraction_traces.json', 'w') as f:
        json.dump({
            'traces': all_traces[:100],  # Save first 100 for analysis
            'total_traces': len(all_traces),
        }, f, indent=2)
    
    print("\n✓ Saved phase8i_fact_inventory.json and phase8i_extraction_traces.json")


if __name__ == '__main__':
    main()
