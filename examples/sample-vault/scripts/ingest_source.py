#!/usr/bin/env python3
"""Stage one local capture for provenance review without changing the brain."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import sys


def stage(vault, source, source_type='manual'):
    root, source = Path(vault).expanduser().resolve(), Path(source).expanduser().resolve()
    if not (root / 'CODEX.md').is_file() or not (root / 'references/source-ledger.json').is_file():
        raise ValueError('Expected a canonical Flow vault')
    if not source.is_file() or source.stat().st_size > 10 * 1024 * 1024:
        raise ValueError('Source must be a local file of at most 10 MiB')
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    name = re.sub(r'[^\w. -]+', '', source.name).strip(' .')[:120] or 'capture'
    folder = root / '.inbox/source-captures' / digest
    if folder.is_symlink() or not folder.resolve().is_relative_to(root):
        raise ValueError('Staging path escapes the vault')
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / name
    if target.is_symlink():
        raise ValueError('Staging target is a symlink')
    if target.exists() and hashlib.sha256(target.read_bytes()).hexdigest() != digest:
        raise ValueError('Existing staged capture differs; preserve it for review')
    if not target.exists():
        shutil.copyfile(source, target)
    result = {'staged_path': target.relative_to(root).as_posix(), 'sha256': digest,
              'source_type': source_type, 'state': 'awaiting-provenance-review',
              'canonical_changed': False, 'claims_imported': 0,
              'next': 'Review publisher, URL or commit, dates, source role, rights, and affected claims before capture into .raw and ledgers'}
    receipt = folder / 'staging.json'
    if not receipt.exists():
        receipt.write_text(json.dumps(result, indent=2) + '\n')
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--vault', required=True)
    parser.add_argument('--file', required=True)
    parser.add_argument('--source-type', default='manual')
    args = parser.parse_args(argv)
    try:
        print(json.dumps(stage(args.vault, args.file, args.source_type), indent=2)); return 0
    except (OSError, ValueError) as exc:
        print(json.dumps({'error': str(exc)})); return 1


if __name__ == '__main__':
    sys.exit(main())
