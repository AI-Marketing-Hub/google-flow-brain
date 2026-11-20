#!/usr/bin/env python3
"""Find and validate dated Flow operator knowledge. This CLI never controls a browser."""
import argparse
from collections import Counter
from datetime import date
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
KINDS = {'controls': 'ui-controls.json', 'shortcuts': 'linux-shortcuts.json', 'tools': 'tools-catalog.json'}
IMPACTS = {'read', 'navigate', 'draft-input', 'asset-upload', 'account-write', 'credit-spend', 'publication', 'destructive', 'unknown'}
STATUSES = {'documented', 'observed', 'tested', 'unavailable'}


def read(root, name):
    return json.loads((Path(root) / 'references/operator' / name).read_text())


def validate_resources(root=ROOT, as_of=None):
    root = Path(root); today = as_of or date.today(); errors = []; counts = {}
    sources = {x['id'] for x in json.loads((root / 'references/source-ledger.json').read_text())['sources']}
    for kind, file in KINDS.items():
        data = read(root, file); rows = data['items']; counts[kind] = len(rows)
        if data['version'] != 1:
            errors.append(kind + ': unsupported version')
        if date.fromisoformat(data['verified']) > today or date.fromisoformat(data['refresh_due']) < today:
            errors.append(kind + ': outside verification window')
        ids = [x['id'] for x in rows]
        if len(ids) != len(set(ids)):
            errors.append(kind + ': duplicate identifiers')
        for row in rows:
            if row['status'] == 'tested':
                if kind == 'controls' and (row.get('action_tested') is not True or not row.get('action_test_evidence')):
                    errors.append(row['id'] + ': action test lacks retained evidence')
                if kind == 'shortcuts' and not row.get('live_evidence'):
                    errors.append(row['id'] + ': shortcut test lacks retained evidence')
            if row['status'] not in STATUSES:
                errors.append(row['id'] + ': invalid status')
            if not row.get('source_ids') or not set(row['source_ids']) <= sources:
                errors.append(row['id'] + ': missing source attribution')
            if kind == 'controls':
                if row['impact'] not in IMPACTS:
                    errors.append(row['id'] + ': invalid impact')
                selector = row['selector']
                if sum(name in selector for name in ['name', 'name_pattern', 'name_template']) != 1:
                    errors.append(row['id'] + ': selector requires exactly one name source')
                if selector['method'] not in {'getByRole', 'getByLabel', 'getByText'}:
                    errors.append(row['id'] + ': unsupported locator')
                if re.search(r'mat-(?:button|mdc|radio)|nth\(', json.dumps(selector)):
                    errors.append(row['id'] + ': unstable native or positional selector')
                if not row.get('preconditions') or not row.get('expected_result'):
                    errors.append(row['id'] + ': missing action contract')
                if row['impact'] in {'account-write', 'credit-spend', 'publication', 'destructive', 'unknown'} and row['allow_unapproved_action']:
                    errors.append(row['id'] + ': effectful action marked automatic')
            elif kind == 'shortcuts':
                if not row['contexts'] or row['impact'] not in IMPACTS:
                    errors.append(row['id'] + ': shortcut lacks context or impact')
            else:
                if row['invocation_status'] != 'not-tested' and not row.get('invocation_evidence'):
                    errors.append(row['id'] + ': invocation claim lacks evidence')
                if row['cost']['status'] == 'unknown' and row['cost']['credits'] is not None:
                    errors.append(row['id'] + ': unknown cost converted to a number')
                if not row['author'] or not row['category'] or not row['description']:
                    errors.append(row['id'] + ': missing catalogue metadata')
        if any(x in data for x in ['cookies', 'credentials', 'access_token']):
            errors.append(kind + ': private session state present')
    controls = read(root, 'ui-controls.json')
    captures = controls.get('evidence_captures', [controls['evidence_capture']])
    surfaces = {}
    raw_hashes = {row['path']: row['sha256'] for row in json.loads((root / '.raw/.manifest.json').read_text())['sources']}
    for rel in captures:
        path = (root / rel).resolve()
        if not path.is_relative_to(root.resolve()):
            errors.append('capture escapes vault: ' + rel)
            continue
        if rel not in raw_hashes or hashlib.sha256(path.read_bytes()).hexdigest() != raw_hashes.get(rel):
            errors.append('capture hash differs from retained manifest: ' + rel)
        source = json.loads(path.read_text())
        for key, value in source['surfaces'].items():
            if key in surfaces:
                errors.append('ambiguous evidence surface: ' + key)
            surfaces[key] = value
    for control in controls['items']:
        if control['status'] in {'observed', 'tested'}:
            if not control.get('evidence'):
                errors.append(control['id'] + ': missing observed evidence')
            for evidence in control.get('evidence', []):
                surface = surfaces.get(evidence)
                labels = {(x['role'], x['name']) for x in surface.get('labels', [])} if surface else set()
                snapshot = surface.get('snapshot', '') if surface else ''
                for match in re.finditer(r'role=(\w+)\[name="((?:\\.|[^"])*)"i?\]', snapshot):
                    labels.add((match[1], json.loads('"' + match[2] + '"')))
                for match in re.finditer(r'^\s*- (\w+) "((?:\\.|[^"])*)"', snapshot, re.M):
                    role = 'img' if match[1] == 'image' else match[1]
                    labels.add((role, json.loads('"' + match[2] + '"')))
                selector = control['selector']
                if selector['method'] == 'getByRole':
                    found = ((selector.get('role'), selector['name']) in labels) if 'name' in selector else any((selector.get('role'), label) in labels for label in control['observed_labels'])
                elif selector['method'] == 'getByLabel':
                    found = any(re.search(r'^\s*- ' + re.escape(json.dumps(label, ensure_ascii=False)) + r' .*\[id=', snapshot, re.M) for label in [selector.get('name', '')])
                else:
                    found = any(selector.get('name') == name for role, name in labels)
                observed_union = set()
                for key in control.get('evidence', []):
                    item = surfaces.get(key, {})
                    observed_union.update(label['name'] for label in item.get('labels', []))
                    for match in re.finditer(r'role=\w+\[name="((?:\\.|[^"])*)"i?\]|^\s*- \w+ "((?:\\.|[^"])*)"', item.get('snapshot', ''), re.M):
                        observed_union.add(json.loads('"' + (match[1] if match[1] is not None else match[2]) + '"'))
                    for match in re.finditer(r'^\s*- ("(?:\\.|[^"])*") .*\[id=', item.get('snapshot', ''), re.M):
                        observed_union.add(json.loads(match[1]))
                if not set(control['observed_labels']) <= observed_union:
                    errors.append(control['id'] + ': observed label list contains unsupported values')
                if 'name' in selector and selector['name'] not in control['observed_labels']:
                    errors.append(control['id'] + ': selector name differs from observed evidence')
                if 'name_pattern' in selector:
                    try:
                        if not all(re.fullmatch(selector['name_pattern'], label) for label in control['observed_labels']):
                            errors.append(control['id'] + ': selector pattern differs from observed evidence')
                    except re.error:
                        errors.append(control['id'] + ': invalid selector pattern')
                if 'name_template' in selector and selector['name_template'] not in {'runtime asset title', 'runtime asset title Image', 'runtime asset title Video', 'runtime account balance'}:
                    errors.append(control['id'] + ': unsupported runtime selector template')
                if not found:
                    errors.append(control['id'] + ': observed label absent from retained surface')
    runtime = read(root, 'runtime-status.json')
    for key in ['live_input_enabled', 'live_dispatch_enabled']:
        if type(runtime.get(key)) is not bool:
            errors.append('runtime gate is not explicit: ' + key)
    if not runtime.get('reason') or not runtime.get('evidence_class'):
        errors.append('runtime gate lacks explanation or evidence class')
    if runtime.get('live_input_enabled') is not True:
        for control in controls['items']:
            if control['impact'] == 'draft-input' and (control['allow_unapproved_action'] or not control.get('blocked_by_runtime_status')):
                errors.append(control['id'] + ': input registry bypasses blocked runtime')
    for rel in ['scripts/flow_browser_actions.js', 'schemas/operator-approval.schema.json', 'scripts/flow_reconcile.py']:
        if not (root / rel).is_file():
            errors.append('missing runtime resource: ' + rel)
    return {'passed': not errors, 'evidence_class': 'offline-resource-contract', 'as_of': today.isoformat(),
            'counts': counts, 'errors': errors, 'browser_executed_by_this_check': False}


def coverage(root=ROOT):
    controls = read(root, KINDS['controls']); shortcuts = read(root, KINDS['shortcuts']); tools = read(root, KINDS['tools'])
    return {'version': 1, 'scope': controls['scope'], 'verified': controls['verified'],
            'controls': {'total': len(controls['items']), 'status': dict(Counter(x['status'] for x in controls['items'])),
                         'impact': dict(Counter(x['impact'] for x in controls['items']))},
            'shortcuts': {'total': len(shortcuts['items']), 'status': dict(Counter(x['status'] for x in shortcuts['items']))},
            'tools': {'metadata_entries': len(tools['items']), 'collections': dict(Counter(x['collection'] for x in tools['items'])),
                      'invocation_status': dict(Counter(x['invocation_status'] for x in tools['items']))},
            'surfaces': read(root, 'surfaces.json')['items'],
            'runtime': read(root, 'runtime-status.json'),
            'all_flow_controls_verified': False,
            'limits': ['One dated desktop UI cohort; no promise of future or account-gated controls',
                       'Tool metadata is observed; tool internals and generation behavior remain untested',
                       'Browser helpers have offline adversarial tests; live input and dispatch are blocked after an unplanned generation']}


def find(query, kind, root=ROOT, limit=12):
    terms = query.casefold().split(); matches = []
    for group in KINDS if kind == 'all' else [kind]:
        for row in read(root, KINDS[group])['items']:
            haystack = json.dumps(row, ensure_ascii=False).casefold()
            if all(term in haystack for term in terms):
                matches.append({'kind': group, **row})
    return {'query': query, 'runtime': read(root, 'runtime-status.json'), 'matches_total': len(matches), 'returned': matches[:limit], 'truncated': len(matches) > limit}


def draft_approval(project, project_url):
    """Bind existing files into a non-authorizing template for a reviewable run."""
    from flow_studio import validate, load_json, REGISTRY
    project = Path(project).resolve(); plan_file = project / 'production-plan.json'
    for name in ['production-plan.json', 'preflight.json']:
        if not (project / name).resolve().is_relative_to(project):
            raise ValueError('Approval input escapes project: ' + name)
    plan = load_json(plan_file)
    if not re.fullmatch(r'https://flow\.google\.com/project/[a-f0-9-]+', project_url):
        raise ValueError('Use the observed Flow project URL without an editor or Tool suffix')
    report = validate(plan, load_json(REGISTRY))
    if not report['valid']:
        raise ValueError('Resolve preflight before preparing an approval: ' + json.dumps(report))
    preflight = project / 'preflight.json'
    if not preflight.is_file() or json.loads(preflight.read_text()).get('plan_sha256') != report['plan_sha256']:
        raise ValueError('Run flow_project.py preflight first; this command does not overwrite its report')
    digest = lambda f: hashlib.sha256(f.read_bytes()).hexdigest()
    shots = []
    for row in report['shots']:
        if row['model'] != 'omni-flash-1.2' or row['mode'] != 'references' or len(row['references']) != 1:
            raise ValueError('The guarded browser helper currently supports Omni 1.2 with one image ingredient')
        prompt = project / 'prompts' / (row['id'] + '.txt')
        if not prompt.resolve().is_relative_to(project) or not prompt.is_file():
            raise ValueError('Create the actual copy-ready prompt file: prompts/' + row['id'] + '.txt')
        normalize = lambda text: ' '.join(text.split())
        expected_prompt = row['prompt'] + '\n\nSound: ' + row['audio']
        if normalize(prompt.read_text()) != normalize(expected_prompt):
            raise ValueError('Copy-ready prompt differs from plan: ' + row['id'])
        asset = plan['assets'][row['references'][0]]
        asset_path = (project / asset['file']).resolve()
        if not asset_path.is_relative_to(project) or digest(asset_path) != asset.get('sha256'):
            raise ValueError('Actual reference bytes do not match a private project file')
        shots.append({'id': row['id'], 'take': 'T01', 'prompt_file': prompt.relative_to(project).as_posix(),
                      'prompt_sha256': digest(prompt), 'quoted_credits': None,
                      'profile': {'media': 'Video', 'type': 'Ingredients', 'modelLabel': 'Omni 1.2 Flash',
                                  'aspect': row['aspect'], 'resolution': row['resolution'], 'duration': row['duration'], 'outputs': row['outputs']},
                      'references': [{'file': asset['file'], 'sha256': asset['sha256'], 'native_media_id': None}]})
    return {'version': 1, 'id': 'operator-run-' + report['plan_sha256'][:12], 'status': 'draft',
            'authority': 'not-approved', 'user_message': '', 'project_url': project_url,
            'plan_file': 'production-plan.json', 'plan_file_sha256': digest(plan_file),
            'preflight_file': 'preflight.json', 'preflight_file_sha256': digest(preflight),
            'plan_semantic_sha256': report['plan_sha256'], 'max_credits': plan.get('credit_budget'),
            'retry_limit': 0, 'shots': shots,
            'instructions': 'Record actual quotes and native media bindings. Obtain explicit user approval for the exact packet before changing status or enabling project generation. This draft grants no authority.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__); parser.add_argument('--root', type=Path, default=ROOT)
    sub = parser.add_subparsers(dest='command', required=True)
    sub.add_parser('validate'); sub.add_parser('coverage')
    rec = sub.add_parser('reconcile'); rec.add_argument('project', type=Path); rec.add_argument('--record', required=True)
    search = sub.add_parser('find'); search.add_argument('query'); search.add_argument('--kind', choices=['all', *KINDS], default='all'); search.add_argument('--limit', type=int, default=12)
    draft = sub.add_parser('draft-approval'); draft.add_argument('project', type=Path); draft.add_argument('--project-url', required=True)
    args = parser.parse_args()
    try:
        if args.command == 'validate': result = validate_resources(args.root)
        elif args.command == 'coverage': result = coverage(args.root)
        elif args.command == 'find':
            if not 1 <= args.limit <= 100: raise ValueError('limit must be 1 through 100')
            result = find(args.query, args.kind, args.root, args.limit)
        elif args.command == 'reconcile':
            from flow_reconcile import reconcile
            result = reconcile(args.project, args.record)
        else: result = draft_approval(args.project, args.project_url)
        print(json.dumps(result, indent=2)); return 1 if result.get('passed') is False else 0
    except (ValueError, KeyError, OSError, TypeError) as exc:
        print(json.dumps({'passed': False, 'errors': [str(exc)]})); return 1


if __name__ == '__main__':
    sys.exit(main())
