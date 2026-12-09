#!/usr/bin/env python3
"""Build deterministic generated exports and a synthetic prompt packet."""
import argparse
from datetime import date
import json
from pathlib import Path

from export_vault import export_vault, ROOT
from flow_studio import load_json, validate, render


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, default=ROOT / 'examples/sample-vault')
    parser.add_argument('--template', action='store_true')
    args = parser.parse_args(argv)
    out = args.out if not args.template else ROOT / 'assets/template-brain'
    export_vault(out, replace_generated=True)
    if not args.template:
        data = load_json(ROOT / 'examples/production-plan.json')
        registry = load_json(ROOT / 'tests/fixtures/capabilities-2026-11-13.json')
        report = validate(data, registry, date.fromisoformat(registry['verified']))
        if not report['valid']:
            raise SystemExit(json.dumps(report))
        report['historical_replay'] = True
        (out / 'production-preflight.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8', newline='\n')
        (out / 'production-packet.md').write_text(render(report), encoding='utf-8', newline='\n')
    print(out)


if __name__ == '__main__':
    main()
