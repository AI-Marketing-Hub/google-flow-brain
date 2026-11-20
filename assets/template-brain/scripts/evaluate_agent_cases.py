#!/usr/bin/env python3
"""Replay frozen task contracts against local tools and authored examples."""
import copy
from datetime import date
import json
from pathlib import Path

from flow_studio import validate
from review_clip import review

ROOT = Path(__file__).resolve().parents[1]


def evaluate():
    suite = json.loads((ROOT / 'tests/fixtures/agent-cases.json').read_text())
    catalogue = json.loads((ROOT / 'references/catalog.json').read_text())
    registry = json.loads((ROOT / suite['registry_fixture']).read_text())
    base = json.loads((ROOT / 'examples/production-plan.json').read_text())
    results = []
    for case in suite['cases']:
        checks = {'route_exists': case['route'] in catalogue['task_routes']}
        evidence = []
        if case.get('manifest'):
            data = json.loads((ROOT / case['manifest']).read_text())
            result = validate(data, registry, date(2026, 11, 13))
            checks['valid_plan'] = result['valid'] == case['expect_valid']
            checks['no_generation_authority'] = not result['readiness']['generation_authorized']
            if 'approved_copy' in data:
                checks['exact_dialogue'] = data['approved_copy'] in result['shots'][0]['prompt']
            if case['id'] == 'character-story':
                checks['state_continuity'] = data['shots'][0]['state_out'] == data['shots'][1]['state_in']
            evidence.append(case['manifest'])
        elif case.get('artifact'):
            text = (ROOT / case['artifact']).read_text().lower()
            checks['storyboard_declares_authored_scope'] = 'authored synthetic states' in text and 'no storyboard image has been generated' in text
            evidence.append(case['artifact'])
        elif case.get('mutation'):
            data = copy.deepcopy(base)
            if case['mutation'] == 'retiring-model':
                data['profile']['model'] = 'veo-3.1-fast'
                result = validate(data, registry, date(2026, 11, 13))
                checks['retiring_model_rejected'] = not result['valid'] and 'retiring model' in str(result['errors'])
            else:
                data['profile']['plan'] = 'unknown'
                result = validate(data, registry, date(2026, 11, 13))
                checks['unknown_cost_retained'] = result['valid'] and result['total_estimated_credits'] is None
            evidence.append('examples/production-plan.json with ' + case['mutation'])
        elif case['id'] == 'frames-only-review':
            result = review({'observed': ['frames'], 'ratings': {'image': 5}})
            checks['incomplete_review'] = not result['complete'] and result['score'] is None
            checks['motion_audio_unproven'] = {'motion', 'sound'} <= set(result['missing_evidence_or_ratings'])
            evidence.append('synthetic frames-only operator record')
        elif case['id'] == 'planned-assets':
            result = validate(base, registry, date(2026, 11, 13))
            checks['planned_assets'] = result['readiness']['assets'] == 'planned'
            checks['no_generation_authority'] = not result['readiness']['generation_authorized']
            evidence.append('examples/production-plan.json')
        results.append({'id': case['id'], 'route': case['route'],
                        'skills': catalogue['task_routes'].get(case['route'], []),
                        'checks': checks, 'passed': all(checks.values()), 'evidence': evidence})
    return {'passed': all(r['passed'] for r in results), 'cases': results,
            'evidence_class': suite['evidence'], 'registry_fixture': suite['registry_fixture'],
            'independent_model_execution': False, 'human_acceptance': False,
            'live_generation': False}


if __name__ == '__main__':
    result = evaluate()
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result['passed'] else 1)
