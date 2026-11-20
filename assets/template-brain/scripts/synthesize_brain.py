#!/usr/bin/env python3
"""Preview evidence coverage proposals without replacing curated knowledge."""
import argparse
import json
from pathlib import Path
import sys


def preview(root):
    root = Path(root).resolve()
    ledger = json.loads((root / 'references/source-ledger.json').read_text())
    claims = json.loads((root / 'references/claim-ledger.json').read_text())
    used = {sid for claim in claims['claims'] for sid in claim['source_ids']}
    return {'version': 1, 'mode': 'preview-only', 'writes_to_canonical': False,
            'source_records': len(ledger['sources']), 'claims': len(claims['claims']),
            'background_sources': [s['id'] for s in ledger['sources'] if s['id'] not in used],
            'proposals': ['Review any changed claim against its current source',
                          'Update the owning domain note directly within the authorized task',
                          'Keep background and licensing records outside claim coverage totals'],
            'protected': ['wiki/', 'references/canon/', '.raw/']}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--vault', default=Path(__file__).resolve().parents[1], type=Path)
    args = parser.parse_args(argv)
    try:
        print(json.dumps(preview(args.vault), indent=2)); return 0
    except (OSError, ValueError, KeyError) as exc:
        print(json.dumps({'error': str(exc)})); return 1


if __name__ == '__main__':
    sys.exit(main())
