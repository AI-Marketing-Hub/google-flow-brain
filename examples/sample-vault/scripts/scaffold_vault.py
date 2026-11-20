#!/usr/bin/env python3
"""Create a new self-contained vault snapshot with the actual source inventory."""
import argparse
import json
from pathlib import Path
import re
import sys

from export_vault import export_vault


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--client', required=True)
    parser.add_argument('--client-name', default='')
    parser.add_argument('--owner', required=True)
    parser.add_argument('--out-dir', type=Path, required=True)
    parser.add_argument('--force', action='store_true', help='Compatibility flag; does not bypass existing-folder protection')
    args = parser.parse_args(argv)
    if not re.fullmatch('[a-z0-9]+(?:-[a-z0-9]+)*', args.client):
        parser.error('Use a lowercase slug with letters, numbers, and hyphens')
    try:
        out = export_vault(args.out_dir.expanduser() / args.client)
        (out / 'snapshot-owner.json').write_text(json.dumps({'name': args.client_name or args.client,
            'owner': args.owner, 'source': 'canonical Flow Studio snapshot', 'account_verified': False}, indent=2) + '\n')
        print(out); return 0
    except (OSError, ValueError) as exc:
        print(str(exc), file=sys.stderr); return 1


if __name__ == '__main__':
    sys.exit(main())
