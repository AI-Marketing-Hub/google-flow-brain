#!/usr/bin/env python3
"""Check visible local Markdown path links across the owned package surface."""
import argparse
import json
from pathlib import Path
from urllib.parse import unquote, urlsplit

from _markdown_links import mask_protected_regions, iter_markdown_links
from brain_health import active_file

ROOT = Path(__file__).resolve().parents[1]


def check(root=ROOT):
    root = Path(root).resolve(); errors = []; links = 0; documents = 0
    for path in root.rglob('*.md'):
        if not active_file(root, path) or 'licenses' in path.relative_to(root).parts:
            continue
        documents += 1
        for link in iter_markdown_links(mask_protected_regions(path.read_text())):
            dest = link.destination
            if not dest or dest.startswith('#') or urlsplit(dest).scheme:
                continue
            links += 1
            target = unquote(dest.split('#')[0])
            if not (path.parent / target).exists():
                errors.append({'file': path.relative_to(root).as_posix(), 'target': dest})
    return {'passed': not errors, 'documents': documents, 'local_path_links': links,
            'errors': errors, 'scope': 'owned visible inline Markdown path links; external URLs and heading anchors are not fetched or validated'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--vault', type=Path, default=ROOT)
    result = check(parser.parse_args().vault)
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result['passed'] else 1)
