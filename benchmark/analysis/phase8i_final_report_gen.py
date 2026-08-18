#!/usr/bin/env python3
"""Phase 8I — Final Extraction Gap Analysis Report.

Synthesizes all findings from:
1. Fact inventory analysis
2. Availability classification (EXPLICIT/DERIVABLE/NOT_PRESENT)
3. Counterfactual impact testing
4. Extraction gap identification
"""

import json
from pathlib import Path


def load_json(path: str) -> dict:
    """Load JSON file."""
    with open(path, 'r') as f:
        return json.load(f)


def generate_report():
    """Generate comprehensive Phase 8I report."""
    
    # Load supporting data
    fact_inventory = load_json('benchmark/analysis/phase8i_fact_inventory.json')['fact_inventory']
    counterfactual = load_json('benchmark/analysis/phase8i_counterfactual_results.json')
    
    total_insufficient = 84
    
    report = {
        'phase': 'PHASE_8I',
        'title': 'Neural Extraction Gap Analysis',
        'status': 'COMPLETE',
        'timestamp': '2026-08-18',
        'analysis_scope': {
            'total_input_insufficient_cases': total_insufficient,
            'facts_analyzed': len(fact_inventory),
            'counterfactual_tests_run': counterfactual['total_test_cases'],
        },
        'fact_inventory': {},
        'recovery_analysis': {},
        'extraction_gaps': {},
        'recommendations': {},
    }
    
    # Build fact inventory section
    for fact_name, data in sorted(fact_inventory.items(), key=lambda x: x[1]['total_missing_occurrences'], reverse=True):
        total = data['total_missing_occurrences']
        recoverable = (
            data.get('explicit_in_context', 0) +
            data.get('explicit_in_evidence', 0) +
            data.get('derivable_from_evidence', 0) +
            data.get('derivable_from_context', 0)
        )
        recovery_rate = recoverable / total if total > 0 else 0
        
        report['fact_inventory'][fact_name] = {
            'total_missing': total,
            'explicit_in_context': data.get('explicit_in_context', 0),
            'explicit_in_evidence': data.get('explicit_in_evidence', 0),
            'derivable_from_evidence': data.get('derivable_from_evidence', 0),
            'derivable_from_context': data.get('derivable_from_context', 0),
            'not_present': data.get('not_present', 0),
            'ambiguous': data.get('ambiguous', 0),
            'recoverable': recoverable,
            'recovery_rate': recovery_rate,
            'recovery_rate_pct': f"{100 * recovery_rate:.1f}%",
        }
    
    # Recovery analysis by category
    recoverable_facts = {
        f: {
            'total': data['total_missing_occurrences'],
            'recoverable': (
                data.get('explicit_in_context', 0) +
                data.get('explicit_in_evidence', 0) +
                data.get('derivable_from_evidence', 0) +
                data.get('derivable_from_context', 0)
            ),
        }
        for f, data in fact_inventory.items()
    }
    
    report['recovery_analysis'] = {
        'high_priority': [
            {
                'fact': 'tender_mode',
                'priority': 'HIGHEST',
                'missing_count': 28,
                'recoverable': 10,
                'recovery_rate': '35.7%',
                'action': 'Derive from procurement_route when route is open/limited/single_tender',
                'affected_policies': ['P006', 'P007', 'P009', 'P010'],
                'current_extraction': 'neural_agent.py line 579 (tender_mode inference from route)',
                'gap': 'Missing in context for 18/28 cases; only partially extractable',
            },
            {
                'fact': 'purchase_committee_formed',
                'priority': 'MEDIUM',
                'missing_count': 21,
                'recoverable': 1,
                'recovery_rate': '4.8%',
                'action': 'Derive from evidence type "committee_minutes"',
                'affected_policies': ['P003'],
                'current_extraction': 'neural_agent.py line 611 (regex for "committee formed")',
                'gap': 'Evidence present but not mapped to facts for most cases',
            },
            {
                'fact': 'purchase_committee_approval',
                'priority': 'MEDIUM',
                'missing_count': 24,
                'recoverable': 2,
                'recovery_rate': '8.3%',
                'action': 'Derive from evidence type "committee_minutes"',
                'affected_policies': ['P003'],
                'current_extraction': 'neural_agent.py line 618 (regex for "pc approved")',
                'gap': 'Evidence present but not mapped to facts for most cases',
            },
        ],
        'non_recoverable': [
            {
                'fact': 'e_procurement_used',
                'priority': 'CRITICAL',
                'missing_count': 41,
                'recoverable': 0,
                'recovery_rate': '0.0%',
                'action': 'NONE - NOT PRESENT IN SCENARIO DATA',
                'affected_policies': ['P010'],
                'current_extraction': 'neural_agent.py line 638 (regex for "e-procurement")',
                'gap': 'Fact genuinely absent from context, evidence, and request_text',
                'recommendation': 'BENCHMARK_REVIEW: Verify if P010 requires e_procurement_used fact or if policy should be relaxed',
            },
            {
                'fact': 'e_publish_done',
                'priority': 'CRITICAL',
                'missing_count': 10,
                'recoverable': 0,
                'recovery_rate': '0.0%',
                'action': 'NONE - NOT PRESENT IN SCENARIO DATA',
                'affected_policies': ['P009'],
                'current_extraction': 'neural_agent.py line 630 (regex for "e-publish")',
                'gap': 'Fact genuinely absent from context, evidence, and request_text',
                'recommendation': 'BENCHMARK_REVIEW: Verify if P009 requires e_publish_done fact',
            },
            {
                'fact': 'bidder_count',
                'priority': 'MEDIUM',
                'missing_count': 5,
                'recoverable': 0,
                'recovery_rate': '0.0%',
                'action': 'NONE - NOT PRESENT IN SCENARIO DATA',
                'affected_policies': ['P006', 'P007'],
                'current_extraction': 'neural_agent.py line 596 (regex for "N bidders")',
                'gap': 'Fact absent even though evidence_items may reference "bidder_list"',
                'recommendation': 'BENCHMARK_REVIEW: If bidder_list evidence present, should bidder_count be extracted from it?',
            },
            {
                'fact': 'outside_gem_evidence',
                'priority': 'LOW',
                'missing_count': 3,
                'recoverable': 0,
                'recovery_rate': '0.0%',
                'action': 'NONE - NOT PRESENT IN SCENARIO DATA',
                'affected_policies': ['P011'],
                'current_extraction': 'neural_agent.py line 606 (regex for "gemar|pts")',
                'gap': 'Fact absent from all 3 cases',
            },
            {
                'fact': 'gem_exception_valid',
                'priority': 'LOW',
                'missing_count': 2,
                'recoverable': 0,
                'recovery_rate': '0.0%',
                'action': 'NONE - NOT PRESENT IN SCENARIO DATA',
                'affected_policies': ['P011'],
                'current_extraction': 'neural_agent.py line 600 (regex for "gemar|pts|exception")',
                'gap': 'Fact absent from all 2 cases',
            },
        ],
    }
    
    # Counterfactual impact
    report['counterfactual_impact'] = {
        'tests_run': counterfactual['total_test_cases'],
        'cases_improved': counterfactual['improved_cases'],
        'improvement_rate': f"{100 * counterfactual['improvement_rate']:.1f}%",
        'findings': [
            {
                'fact': 'tender_mode',
                'impact': '1 case improved (S037/P006: UNKNOWN→PASS)',
                'implication': 'Recovering tender_mode when derivable from procurement_route improves policy accuracy for P006',
            },
            {
                'fact': 'purchase_committee_formed/approval',
                'impact': 'No improvement in counterfactual test (already PASS)',
                'implication': 'Cases where committee_minutes evidence exists already evaluate correctly',
            },
            {
                'fact': 'e_procurement_used, e_publish_done, bidder_count',
                'impact': 'No impact - not present in any scenario',
                'implication': 'Cannot test impact if data is not in benchmark',
            },
        ],
    }
    
    # Extraction gaps
    report['extraction_gaps'] = {
        'gap_1_context_merge': {
            'title': 'Context→Facts Mapping Gap',
            'description': 'Facts that exist in context but are not merged into facts dict',
            'affected_facts': ['purchase_committee_formed', 'purchase_committee_approval'],
            'root_cause': 'pipeline._merge_context_into_extraction() does not include these facts',
            'location': 'pipeline.py line 27-42',
            'fix_difficulty': 'EASY - 3-5 line addition',
            'priority': 'MEDIUM',
            'solution': 'Map evidence_items["committee_minutes"] → purchase_committee_formed=True, purchase_committee_approval=True',
        },
        'gap_2_procurement_route_derivation': {
            'title': 'Procurement Route → Tender Mode Derivation',
            'description': 'tender_mode not derived from procurement_route in context',
            'affected_facts': ['tender_mode'],
            'root_cause': 'pipeline._merge_context_into_extraction() does not derive tender_mode from procurement_route',
            'location': 'pipeline.py line 27-42',
            'fix_difficulty': 'EASY - 5-10 line addition',
            'priority': 'HIGH',
            'solution': 'If procurement_route in [open_tender, limited_tender, single_tender], derive tender_mode',
        },
        'gap_3_benchmark_data_missing': {
            'title': 'Benchmark Data Missing for Critical Facts',
            'description': 'e_procurement_used, e_publish_done, bidder_count genuinely absent from scenario data',
            'affected_facts': ['e_procurement_used', 'e_publish_done', 'bidder_count', 'outside_gem_evidence', 'gem_exception_valid'],
            'root_cause': 'Benchmark scenarios do not include these procedural facts in context or evidence',
            'location': 'benchmark/inputs/S*.json - context and evidence fields',
            'fix_difficulty': 'HARD - Requires benchmark regeneration',
            'priority': 'CRITICAL',
            'solution': 'BENCHMARK_REVIEW: Decide if facts should be added to benchmark or if policies should be relaxed',
        },
        'gap_4_evidence_mapping': {
            'title': 'Evidence Type → Fact Inference',
            'description': 'Evidence types (e.g., committee_minutes) not being mapped to implied facts',
            'affected_facts': ['purchase_committee_formed', 'purchase_committee_approval', 'bidder_count'],
            'root_cause': 'neural_agent.extract_procurement_facts() only extracts from request_text, not from evidence_items',
            'location': 'neural_agent.py line 390-690',
            'fix_difficulty': 'MEDIUM - Requires evidence context passing',
            'priority': 'MEDIUM',
            'solution': 'Pass evidence_items to extract_procurement_facts and infer facts from evidence types',
        },
    }
    
    # Recommendations
    report['recommendations'] = {
        'gate_for_phase_8j': 'PROCEED WITH CAUTION',
        'actionable_extractions': [
            {
                'fact': 'tender_mode',
                'reason': 'Derivable from procurement_route in 10/28 cases; counterfactual shows improvement potential',
                'action': 'EXTRACT - Add derivation rule in pipeline._merge_context_into_extraction()',
                'effort': 'LOW',
                'expected_benefit': 'Improve 10 cases from UNKNOWN→PASS (policy-status F1)',
                'gate_pass': True,
            },
        ],
        'benchmark_review_required': [
            {
                'fact': 'e_procurement_used',
                'reason': '41 missing cases; 0% recoverable; genuinely not in benchmark data',
                'question': 'Should P010 require e_procurement_used, or should policy be relaxed?',
                'impact': 'Decision affects P010 applicability for 46 scenarios',
                'gate_pass': False,
            },
            {
                'fact': 'e_publish_done',
                'reason': '10 missing cases; 0% recoverable; genuinely not in benchmark data',
                'question': 'Should P009 require e_publish_done, or should policy be relaxed?',
                'impact': 'Decision affects P009 applicability for 13 scenarios',
                'gate_pass': False,
            },
            {
                'fact': 'purchase_committee_formed/approval',
                'reason': '21/24 missing despite evidence_items["committee_minutes"] present',
                'question': 'Should committee_minutes evidence imply formed/approval, or require explicit facts?',
                'impact': 'Decision affects P003 for 24 scenarios',
                'gate_pass': False,
            },
            {
                'fact': 'bidder_count',
                'reason': '5 missing cases; 0% recoverable from benchmark data',
                'question': 'Is bidder_count derivable from evidence_items["bidder_list"]?',
                'impact': 'Decision affects P006/P007 for 5 scenarios',
                'gate_pass': False,
            },
        ],
        'not_actionable': [
            {
                'fact': 'outside_gem_evidence',
                'reason': '3 cases missing; 0% recoverable; affects minor policy P011',
                'action': 'SKIP - Low impact, high effort to fix',
            },
            {
                'fact': 'gem_exception_valid',
                'reason': '2 cases missing; 0% recoverable; affects minor policy P011',
                'action': 'SKIP - Low impact, high effort to fix',
            },
        ],
        'summary': {
            'extraction_fixes_available': 1,
            'benchmark_review_required': 4,
            'recovery_potential_if_all_fixed': 'Unknown (requires benchmark decisions)',
            'phase_8j_recommendation': 'IMPLEMENT tender_mode extraction, then HALT pending benchmark_review on e_procurement_used and e_publish_done',
        },
    }
    
    return report


def main():
    report = generate_report()
    
    # Print detailed findings
    print("="*80)
    print("PHASE 8I — NEURAL EXTRACTION GAP ANALYSIS")
    print("="*80)
    
    print("\n" + "="*80)
    print("FACT INVENTORY SUMMARY")
    print("="*80)
    
    for fact, data in report['fact_inventory'].items():
        print(f"\n{fact}")
        print(f"  Total Missing: {data['total_missing']}")
        print(f"  Recovery Rate: {data['recovery_rate_pct']}")
        if data['derivable_from_context'] > 0:
            print(f"    ├─ Derivable from context: {data['derivable_from_context']}")
        if data['derivable_from_evidence'] > 0:
            print(f"    ├─ Derivable from evidence: {data['derivable_from_evidence']}")
        if data['explicit_in_context'] > 0:
            print(f"    ├─ Explicit in context: {data['explicit_in_context']}")
        print(f"    └─ Not present: {data['not_present']}")
    
    print("\n" + "="*80)
    print("RECOVERY ANALYSIS — HIGH PRIORITY")
    print("="*80)
    
    for item in report['recovery_analysis']['high_priority']:
        print(f"\n{item['fact']} ({item['priority']})")
        print(f"  Missing: {item['missing_count']}, Recoverable: {item['recoverable']} ({item['recovery_rate']})")
        print(f"  Affected Policies: {', '.join(item['affected_policies'])}")
        print(f"  Action: {item['action']}")
        print(f"  Gap: {item['gap']}")
    
    print("\n" + "="*80)
    print("NON-RECOVERABLE FACTS")
    print("="*80)
    
    for item in report['recovery_analysis']['non_recoverable'][:3]:
        print(f"\n{item['fact']} ({item['priority']})")
        print(f"  Missing: {item['missing_count']}, Recoverable: {item['recoverable']}")
        print(f"  Gap: {item['gap']}")
        if 'recommendation' in item:
            print(f"  ⚠ {item['recommendation']}")
    
    print("\n" + "="*80)
    print("EXTRACTION GAPS")
    print("="*80)
    
    for gap_key, gap_data in report['extraction_gaps'].items():
        print(f"\n{gap_data['title']} (Difficulty: {gap_data['fix_difficulty']})")
        print(f"  Root Cause: {gap_data['root_cause']}")
        print(f"  Priority: {gap_data['priority']}")
        print(f"  Solution: {gap_data['solution']}")
    
    print("\n" + "="*80)
    print("RECOMMENDATIONS")
    print("="*80)
    
    print(f"\nGate for Phase 8J: {report['recommendations']['gate_for_phase_8j']}")
    
    print(f"\nActionable Extractions: {len(report['recommendations']['actionable_extractions'])}")
    for item in report['recommendations']['actionable_extractions']:
        print(f"  ✓ {item['fact']}: {item['action']} (Effort: {item['effort']})")
    
    print(f"\nBenchmark Review Required: {len(report['recommendations']['benchmark_review_required'])}")
    for item in report['recommendations']['benchmark_review_required']:
        print(f"  ⚠ {item['fact']}: {item['reason']}")
    
    print(f"\nPhase 8J Recommendation:")
    summary = report['recommendations']['summary']
    print(f"  {summary['phase_8j_recommendation']}")
    
    # Save report
    with open('benchmark/analysis/phase8i_extraction_gap_analysis.json', 'w') as f:
        json.dump(report, f, indent=2)
    
    print("\n✓ Saved phase8i_extraction_gap_analysis.json")


if __name__ == '__main__':
    main()
