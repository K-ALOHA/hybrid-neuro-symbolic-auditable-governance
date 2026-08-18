import json
from pathlib import Path
from pipeline import GovernancePipeline

ANALYSIS_DIR = Path(__file__).resolve().parent
REPO_ROOT = ANALYSIS_DIR.parent
pipe = GovernancePipeline()
pids = ['S049','S059','S069']
details = {}
for sid in pids:
    scenario = json.load(open(REPO_ROOT / 'inputs' / f'{sid}.json'))
    req = scenario['input']['request_text']
    forensic = json.load(open(REPO_ROOT / 'analysis' / 'forensic_traces.json'))
    before = next((d for d in forensic if d['scenario']==sid), None)
    out = pipe.run(req, evidence=scenario.get('evidence'))
    gov = out['governor']
    dec = out['decision']
    trace = {
        'input': req,
        'neural_extraction': before.get('neural') if before else None,
        'neural_extraction_current': out.get('neural_extraction') if 'neural_extraction' in out else None,
        'facts_passed_to_governor': out.get('governor',{}).get('policy_results'),
        'interaction_procurement_route': out.get('governor',{}).get('procurement_route'),
        'facts_used': out.get('governor',{}).get('policy_results'),
        'policy_results': gov.get('policy_results'),
        'evidence_status': {r['policy_id']: r.get('evidence_status',{}) for r in gov.get('policy_results',[])},
        'decision': dec,
    }
    details[sid]=trace

open(REPO_ROOT / 'analysis' / 'p007_cluster_traces.json','w').write(json.dumps(details,indent=2))
print('Wrote benchmark/analysis/p007_cluster_traces.json')
