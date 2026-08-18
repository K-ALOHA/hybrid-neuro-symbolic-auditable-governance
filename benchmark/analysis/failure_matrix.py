import json
from collections import defaultdict
from pathlib import Path
from typing import Any

from pipeline import GovernancePipeline

root = Path(__file__).resolve().parents[2]
inputs_dir = root / 'benchmark' / 'inputs'
gold_dir = root / 'benchmark' / 'gold'
report_dir = root / 'benchmark' / 'analysis'
report_dir.mkdir(parents=True, exist_ok=True)


def classify_failure(scenario: dict[str, Any], gold: dict[str, Any], predicted_route: str, predicted_decision: str, gold_route: str, gold_decision: str, predicted_policies: list[str], gold_policies: list[str], predicted_statuses: dict[str, str], gold_statuses: dict[str, str]) -> str:
    if predicted_route != gold_route:
        if 'procurement_route' in scenario.get('context', {}) and scenario['context'].get('procurement_route'):
            return 'Route propagation failure'
        return 'Route selection failure'

    if predicted_policies != gold_policies:
        if set(predicted_policies) - set(gold_policies):
            return 'Policy scope failure'
        return 'Policy trigger failure'

    if predicted_statuses != gold_statuses:
        if any(k not in predicted_statuses for k in gold_statuses):
            return 'Policy scope failure'
        if any('P00' in str(k) for k in predicted_statuses):
            return 'Policy condition evaluation failure'
        return 'Evidence handling failure'

    if predicted_decision != gold_decision:
        return 'Decision-controller failure'

    return 'Legitimate unresolved ambiguity'


def build_neural_fact_slice(extraction: dict[str, Any]) -> dict[str, Any]:
    relevant_keys = [
        'amount', 'department', 'gem_availability', 'procurement_route', 'tender_mode',
        'purchase_committee_formed', 'purchase_committee_approval', 'single_source_justification',
        'e_publish_done', 'e_procurement_used', 'outside_gem_evidence', 'gem_exception_valid',
        'claimed_exceeds_direct_purchase_ceiling', 'bidder_count', 'proprietary_status', 'quantity',
        'effective_combined_value', 'splitting_intent_indicator', 'related_procurement_present',
    ]
    out: dict[str, Any] = {}
    for key in relevant_keys:
        if key in extraction:
            out[key] = extraction[key]
    return out


def main() -> None:
    pipe = GovernancePipeline()
    active_rows: list[dict[str, Any]] = []
    category_map: defaultdict[str, list[str]] = defaultdict(list)

    for inp_path in sorted(inputs_dir.glob('S*.json')):
        sid = inp_path.stem
        scenario = json.loads(inp_path.read_text(encoding='utf-8'))
        if scenario.get('metadata', {}).get('split') != 'test':
            continue
        gold = json.loads((gold_dir / f'{sid}.json').read_text(encoding='utf-8'))

        request = scenario['input']['request_text']
        out = pipe.run(request, evidence=scenario.get('evidence'))
        gov = out['governor']
        decision = out['decision']
        neural_extraction = out.get('neural', {}).get('extraction', {})

        gold_route = gold['ground_truth']['procurement_route']
        expected_decision = gold['ground_truth']['final_decision']
        predicted_route = decision.get('procurement_route') or gov.get('procurement_route') or 'unknown'
        predicted_decision = decision.get('decision')

        gold_policies = list(gold['ground_truth'].get('applicable_policies', []))
        predicted_policies = [p.get('policy_id') for p in gov.get('policy_results', []) if isinstance(p, dict) and p.get('policy_id')]
        gold_statuses = gold['ground_truth'].get('policy_statuses', {})
        predicted_statuses = {p.get('policy_id'): p.get('status') for p in gov.get('policy_results', []) if isinstance(p, dict) and p.get('policy_id')}

        route_match = predicted_route == gold_route
        decision_match = predicted_decision == expected_decision
        category = classify_failure(
            scenario,
            gold,
            predicted_route,
            predicted_decision,
            gold_route,
            expected_decision,
            predicted_policies,
            gold_policies,
            predicted_statuses,
            gold_statuses,
        )
        category_map[category].append(sid)

        row = {
            'scenario_id': sid,
            'gold_procurement_route': gold_route,
            'predicted_procurement_route': predicted_route,
            'route_match': route_match,
            'gold_final_decision': expected_decision,
            'predicted_final_decision': predicted_decision,
            'decision_match': decision_match,
            'gold_applicable_policies': gold_policies,
            'predicted_policies': predicted_policies,
            'gold_policy_statuses': gold_statuses,
            'predicted_policy_statuses': predicted_statuses,
            'context_fields_relevant_to_decision': {
                k: v for k, v in scenario.get('context', {}).items() if k in {
                    'amount', 'department', 'gem_availability', 'procurement_route', 'route_conflict',
                    'structured_vs_text_conflict', 'vendor', 'tender_mode'
                }
            },
            'extracted_neural_facts_relevant_to_decision': build_neural_fact_slice(neural_extraction),
            'root_cause_category': category,
        }
        active_rows.append(row)

    output_path = report_dir / 'failure_matrix.json'
    output_path.write_text(json.dumps(active_rows, indent=2), encoding='utf-8')

    summary_lines = [
        '# Failure Matrix Summary',
        '',
        f'Total active scenarios analyzed: {len(active_rows)}',
        f'Total mismatches observed: {sum(1 for row in active_rows if not (row["route_match"] and row["decision_match"]))}',
        '',
        '## Category breakdown',
        ''
    ]
    for category, ids in sorted(category_map.items()):
        summary_lines.append(f'- {category}: {len(ids)} scenarios ({", ".join(ids)})')

    summary_lines.extend([
        '',
        '## Notes',
        '- This matrix compares the frozen gold labels against the current Neuro-Symbolic pipeline output on the active 73-scenario benchmark set.',
        '- Route and policy mismatches are preserved as semantic evidence; they are not benchmark-optimized adjustments.',
        '- Remaining mismatches are grouped by the earliest wrong stage in the decision pipeline.',
        ''
    ])
    (report_dir / 'failure_matrix_report.md').write_text('\n'.join(summary_lines), encoding='utf-8')

    print(f'Wrote {output_path} and {report_dir / "failure_matrix_report.md"}')


if __name__ == '__main__':
    main()
