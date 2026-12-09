#!/usr/bin/env python3
"""Read-only integrity, evidence, skills, and native-role verification."""
import argparse
from collections import Counter
from datetime import date
import hashlib
import json
from pathlib import Path
import sys
import tomllib

from brain_health import health, active_file

ROOT = Path(__file__).resolve().parents[1]


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load(path):
    return json.loads(Path(path).read_text())


def safe_file(root, rel):
    if not isinstance(rel, str) or rel.startswith('/') or '..' in Path(rel).parts:
        raise ValueError('unsafe artifact path')
    path = root / rel
    if not path.resolve().is_relative_to(root) or any(parent.is_symlink() for parent in [path, *path.parents] if parent.is_relative_to(root)):
        raise ValueError('symlink or escaped artifact path')
    return path


def load_withheld(root):
    """Raw files deliberately left out of a distribution, bound to their exact hashes."""
    path = root / 'references/withheld-raw.json'
    if not path.is_file():
        return {}
    return {row['path']: row['sha256'] for row in load(path)['files']}


def verify(root=ROOT, as_of=None):
    root = Path(root).resolve(); today = as_of or date.today(); errors = []
    ledger = load(root / 'references/source-ledger.json')
    manifest = load(root / '.raw/.manifest.json')
    withheld = load_withheld(root); absent = set()
    hashes = {}
    for row in manifest['sources']:
        rel = row['path']; path = safe_file(root, rel)
        if rel in hashes:
            errors.append('duplicate raw path: ' + rel)
        hashes[rel] = row['sha256']
        if not path.exists() and not path.is_symlink() and withheld.get(rel) == row['sha256']:
            absent.add(rel)
            continue
        if not path.is_file() or digest(path) != row['sha256']:
            errors.append('raw hash mismatch: ' + rel)
    for rel in sorted(set(withheld) - set(hashes)):
        errors.append('withheld file not in raw manifest: ' + rel)
    actual = {p.relative_to(root).as_posix() for p in (root / '.raw').rglob('*') if p.is_file() and p.name != '.manifest.json'}
    if actual != set(hashes) - absent:
        errors.append('raw inventory differs from hash manifest')
    baseline = load(root / 'references/baseline-raw-manifest.json')
    for row in baseline['sources']:
        if row['path'] in absent:
            if withheld.get(row['path']) != row['sha256']:
                errors.append('original source changed: ' + row['path'])
            continue
        path = safe_file(root, row['path'])
        if not path.is_file() or digest(path) != row['sha256']:
            errors.append('original source changed: ' + row['path'])
    ids = set()
    for source in ledger['sources']:
        if source['id'] in ids:
            errors.append('duplicate source ID: ' + source['id'])
        ids.add(source['id'])
        if source['raw_path'] not in hashes:
            errors.append('unhashed source: ' + source['id'])
        # A pinned capture whose upstream no longer exists cannot be read again; it stays as dated evidence.
        removed = source.get('availability') == 'upstream-removed' and bool(source.get('availability_checked'))
        if (date.fromisoformat(source['refresh_due']) < today and not removed) or date.fromisoformat(source['retrieved']) > today:
            errors.append('source outside verification window: ' + source['id'])
        if 'commit' in source and source['commit'] not in source['url']:
            errors.append('unpinned repository source: ' + source['id'])
        if source.get('role') not in {'claim-evidence', 'background', 'licensing', 'historical', 'navigation'}:
            errors.append('missing source role: ' + source['id'])
    claims = load(root / 'references/claim-ledger.json')
    claim_ids = [c['id'] for c in claims['claims']]
    if len(claim_ids) != len(set(claim_ids)):
        errors.append('duplicate claim ID')
    supporting = claims['supporting_documents']
    for key, rel in supporting.items():
        if not safe_file(root, rel).is_file():
            errors.append('missing local claim evidence: ' + key)
    for claim in claims['claims']:
        if claim['confidence'] not in {'EVIDENCE-BASED', 'PRACTITIONER', 'CONTESTED', 'FOLKLORE'}:
            errors.append('invalid claim confidence: ' + claim['id'])
        if len(claim['source_ids']) != len(set(claim['source_ids'])):
            errors.append('duplicate claim sources: ' + claim['id'])
        for sid in claim['source_ids']:
            if sid not in ids and sid not in supporting:
                errors.append('unknown claim source: ' + sid)
    for source in ledger['sources']:
        expected = {c['id'] for c in claims['claims'] if source['id'] in c['source_ids']}
        if set(source['supports_claims']) != expected:
            errors.append('non-reciprocal source claims: ' + source['id'])
        if bool(expected) != (source['role'] == 'claim-evidence'):
            errors.append('source coverage role mismatch: ' + source['id'])
    catalogue = load(root / 'references/catalog.json')
    configured = {s['id'] for s in catalogue['skills']}
    disk = {p.parent.name for p in (root / 'skills').glob('*/SKILL.md')}
    if configured != disk:
        errors.append('skill catalogue and disk disagree')
    for route, selected in catalogue['task_routes'].items():
        if not selected or not set(selected) <= configured:
            errors.append('invalid skill route: ' + route)
    native = tomllib.loads((root / '.codex/agents/flow-studio.toml').read_text())
    if not all(isinstance(native.get(k), str) and native[k].strip() for k in ['name', 'description', 'developer_instructions']):
        errors.append('native agent lacks required fields')
    if 'agents/flow-studio.md' not in native['developer_instructions']:
        errors.append('native role does not load canonical agent')
    if set(native) & {'sandbox_mode', 'approval_policy', 'model_provider', 'mcp_servers', 'model', 'model_reasoning_effort'}:
        errors.append('native role introduces permission or model overrides')
    for entry in ['AGENTS.md', 'CLAUDE.md', 'GEMINI.md', 'SKILL.md', 'CODEX.md']:
        if 'agents/flow-studio.md' not in (root / entry).read_text():
            errors.append('entrypoint does not route to Flow Studio: ' + entry)
    for path in root.rglob('*'):
        if not path.is_file() or not active_file(root, path) or 'licenses' in path.relative_to(root).parts:
            continue
        if path.suffix not in {'.md', '.py', '.json', '.yaml', '.yml', '.svg', '.txt', '.toml', '.html', '.sh', '.cmd', '.ts', '.base', '.canvas', '.js', '.mjs'}:
            continue
        text = path.read_text()
        if chr(0x2013) in text or chr(0x2014) in text:
            errors.append('prohibited dash in authored scope: ' + path.relative_to(root).as_posix())
    from flow_operator import validate_resources
    operator = validate_resources(root, today)
    errors.extend(operator['errors'])
    graph = health(root)
    errors.extend(graph['errors'])
    return {'passed': not errors, 'evidence': 'offline-local', 'as_of': today.isoformat(),
            'historical_replay': as_of is not None, 'source_records': len(ledger['sources']),
            'source_roles': dict(Counter(s['role'] for s in ledger['sources'])), 'raw_files': len(hashes), 'raw_files_withheld': len(absent),
            'original_raw_files_preserved': len(baseline['sources']), 'claims': len(claims['claims']),
            'skills': len(disk), 'native_definition': 'schema and syntax verified; live discovery not exercised',
            'operator': operator, 'graph': graph, 'errors': errors, 'account_verified': False, 'video_generated': False,
            'human_accepted': False, 'network_calls': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--vault', type=Path, default=ROOT)
    parser.add_argument('--as-of', type=date.fromisoformat)
    args = parser.parse_args()
    try:
        result = verify(args.vault, args.as_of)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        result = {'passed': False, 'errors': [str(exc)]}
    print(json.dumps(result, indent=2)); return 0 if result['passed'] else 1


if __name__ == '__main__':
    sys.exit(main())
