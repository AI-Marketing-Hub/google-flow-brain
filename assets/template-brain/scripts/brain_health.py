#!/usr/bin/env python3
"""Read-only canonical graph, metadata, and resource checks for Flow Studio."""
import argparse
from collections import Counter, defaultdict, deque
from datetime import date
import json
from pathlib import Path
import re
import sys
from urllib.parse import unquote

from _markdown_links import wikilink_bodies

EXCLUDED = {'.raw', '.obsidian', '.git', '.history', '.inbox', '__pycache__', 'projects', 'dist', '.quartz', 'node_modules', 'build'}
GENERATED = {'assets/template-brain', 'examples/sample-vault', 'site/public'}
REQUIRED = {'title', 'type', 'domain', 'status', 'created', 'updated', 'tags', 'confidence', 'related', 'source_ids', 'source_urls'}


def frontmatter(text):
    if not text.startswith('---\n') or '\n---' not in text[4:]:
        raise ValueError('missing frontmatter')
    head, body = text[4:].split('\n---', 1)
    result, current = {}, None
    for line in head.splitlines():
        if not line.strip() or line.lstrip().startswith('#'):
            continue
        if re.match(r'^\s+-\s+', line) and current:
            value = re.sub(r'^\s+-\s+', '', line)
            try:
                value = json.loads(value)
            except ValueError:
                value = value.strip('"\'')
            result[current].append(value)
            continue
        match = re.fullmatch(r'([\w-]+):\s*(.*)', line)
        if not match:
            raise ValueError('unsupported frontmatter line: ' + line)
        current, value = match.groups()
        if current in result:
            raise ValueError('duplicate frontmatter field: ' + current)
        if not value:
            result[current] = []
        else:
            try:
                result[current] = json.loads(value)
            except ValueError:
                result[current] = value.strip('"\'')
    return result, body.lstrip()


def active_file(root, path):
    rel = path.relative_to(root)
    return not any(part in EXCLUDED for part in rel.parts) and not any(rel.as_posix().startswith(prefix + '/') for prefix in GENERATED)


def health(root):
    root = Path(root).resolve()
    errors = []
    pages = sorted((root / 'wiki').rglob('*.md'))
    files = [p for p in root.rglob('*') if p.is_file() and active_file(root, p)]
    # Generated exports are not active graph nodes, but their filenames still
    # matter to a vault resolver. Canonical links must remain unambiguous even
    # when those snapshots are indexed by a different host.
    candidates = [p for p in root.rglob('*') if p.is_file()
                  and not any(part in EXCLUDED for part in p.relative_to(root).parts)]
    byname, bystem = defaultdict(list), defaultdict(list)
    byrel = {p.relative_to(root).as_posix().casefold(): p for p in candidates}
    for path in candidates:
        byname[path.name.casefold()].append(path)
        bystem[path.stem.casefold()].append(path)
    def resolve(target):
        key = unquote(target).lstrip('/').casefold()
        if key in byrel:
            return [byrel[key]]
        if '/' in key and not Path(key).suffix:
            return [p for p in candidates if p.relative_to(root).with_suffix('').as_posix().casefold() == key]
        return byname.get(key, []) if Path(key).suffix else bystem.get(key, [])
    edges, selflinks, duplicates, ambiguous, dead = defaultdict(set), [], [], [], []
    incoming = Counter()
    source_ids = {s['id'] for s in json.loads((root / 'references/source-ledger.json').read_text())['sources']}
    for page in pages:
        rel = page.relative_to(root).as_posix()
        try:
            meta, body = frontmatter(page.read_text())
            absent = REQUIRED - set(meta)
            if absent:
                errors.append(f'{rel}: missing fields {sorted(absent)}')
            conf = meta.get('confidence')
            if conf not in {'evidence-based', 'practitioner', 'contested', 'folklore'}:
                errors.append(f'{rel}: invalid confidence')
            if meta.get('domain') != 'google-flow' or meta.get('status') != 'active':
                errors.append(f'{rel}: invalid domain/status')
            expected = {'domain/google-flow', 'type/' + str(meta.get('type')), 'confidence/' + str(conf)}
            if set(meta.get('tags', [])) != expected:
                errors.append(f'{rel}: inconsistent tags')
            for field in ['created', 'updated']:
                date.fromisoformat(meta.get(field, ''))
            for field in ['related', 'source_ids', 'source_urls']:
                if not isinstance(meta.get(field), list):
                    errors.append(f'{rel}: {field} must be a list')
            for sid in meta.get('source_ids', []):
                if sid not in source_ids:
                    errors.append(f'{rel}: unknown source ID {sid}')
            for target in meta.get('related', []):
                if not (root / target).is_file() or '..' in Path(target).parts:
                    errors.append(f'{rel}: missing related note {target}')
        except (ValueError, TypeError) as exc:
            errors.append(f'{rel}: {exc}')
            continue
        seen = Counter()
        for raw in wikilink_bodies(body):
            target = raw.split('|', 1)[0].split('#', 1)[0].strip()
            if not target:
                continue
            matches = resolve(target)
            if len(matches) > 1:
                ambiguous.append({'source': rel, 'target': target}); continue
            if not matches:
                dead.append({'source': rel, 'target': target}); continue
            dest = matches[0]
            if dest == page:
                selflinks.append({'source': rel, 'target': target})
            if dest in pages and dest != page:
                edges[page].add(dest)
            seen[dest] += 1
        duplicates += [{'source': rel, 'target': p.relative_to(root).as_posix(), 'count': n}
                       for p, n in seen.items() if n > 1]
        # Check standard Markdown paths as well as Obsidian links.
        for target in re.findall(r'\]\(([^)]+)\)', body):
            if target.startswith(('https:', 'http:', 'mailto:', '#')):
                continue
            dest = (page.parent / unquote(target.split('#', 1)[0])).resolve()
            if not dest.is_relative_to(root) or not dest.is_file():
                dead.append({'source': rel, 'target': target})
            elif dest in pages and dest != page:
                edges[page].add(dest)
    for dests in edges.values():
        incoming.update(dests)
    start = root / 'wiki/index.md'
    distances, queue = {start: 0}, deque([start])
    while queue:
        current = queue.popleft()
        for dest in edges[current]:
            if dest not in distances:
                distances[dest] = distances[current] + 1; queue.append(dest)
    orphans = [p.relative_to(root).as_posix() for p in pages if p != start and not incoming[p]]
    unreachable = [p.relative_to(root).as_posix() for p in pages if p not in distances]
    for category, values in [('dead links', dead), ('ambiguous links', ambiguous), ('self links', selflinks),
                             ('duplicate body links', duplicates), ('body orphans', orphans), ('unreachable pages', unreachable)]:
        if values:
            errors.append(f'{category}: {len(values)}')
    catalogue = json.loads((root / 'references/catalog.json').read_text())
    for skill in catalogue['skills']:
        for rel in [skill['path'], *skill['notes']]:
            if not (root / rel).is_file():
                errors.append('missing catalogue resource: ' + rel)
    for rel in [catalogue['agent'], *catalogue['runtime_wrappers']]:
        if not (root / rel).is_file():
            errors.append('missing agent resource: ' + rel)
    for path in (p for p in files if p.suffix == '.canvas'):
        canvas = json.loads(path.read_text())
        ids = {n['id'] for n in canvas['nodes']}
        if len(ids) != len(canvas['nodes']):
            errors.append('duplicate canvas node ID')
        for node in canvas['nodes']:
            if node['type'] == 'file' and not (root / node['file']).is_file():
                errors.append('missing canvas file: ' + node['file'])
        for edge in canvas['edges']:
            if edge['fromNode'] not in ids or edge['toNode'] not in ids:
                errors.append('dangling canvas edge')
    return {'passed': not errors, 'evidence': 'offline-local', 'wiki_notes': len(pages),
            'body_edges': sum(len(x) for x in edges.values()), 'orphans': orphans, 'unreachable': unreachable,
            'max_hops_from_index': max(distances.values()), 'dead_links': dead, 'ambiguous_links': ambiguous,
            'self_links': selflinks, 'duplicate_body_links': duplicates, 'skills': len(catalogue['skills']), 'errors': errors}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--vault', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--template', action='store_true', help='Compatibility flag; generated exports use the same contract')
    args = parser.parse_args()
    try:
        result = health(args.vault)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        result = {'passed': False, 'errors': [str(exc)]}
    print(json.dumps(result, indent=2))
    return 0 if result['passed'] else 1


if __name__ == '__main__':
    sys.exit(main())
