#!/usr/bin/env python3
"""Copy a private Flow runtime without projects or generated vault duplication."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]
TREES = ['wiki', '.obsidian', '_templates', '_attachments', 'skills', 'agents', 'scripts',
         'references', 'docs', 'licenses', 'schemas', 'specs', 'templates', 'tests', '.codex',
         '.claude', '.claude-plugin', 'google_flow_brain', '.raw']
FILES = ['SKILL.md', 'AGENTS.md', 'CLAUDE.md', 'GEMINI.md', 'CODEX.md', 'README.md', 'START HERE.md',
         'CONTINUE.md', 'LICENSE', 'CHANGELOG.md', 'THIRD_PARTY_NOTICES.md', 'RELEASE_CHECKLIST.md',
         'PUBLISHING_NOTICE.md', 'shipping-rules.md', 'Flow Studio.canvas', 'pyproject.toml',
         'install.sh', 'uninstall.sh', '.gitignore', 'setup.py', 'distribution-policy.json']


def install(destination):
    dest = Path(destination).expanduser().resolve()
    if dest == ROOT or dest in ROOT.parents or ROOT in dest.parents:
        raise ValueError('Installation must use a separate runtime folder')
    backup = None
    if dest.exists():
        backup = dest.with_name(dest.name + '.backup.' + datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%f'))
        dest.rename(backup)
    dest.mkdir(parents=True)
    ignore = shutil.ignore_patterns('__pycache__', '*.pyc', '.history')
    try:
        for tree in TREES:
            if (ROOT / tree).exists():
                shutil.copytree(ROOT / tree, dest / tree, ignore=ignore)
        for path in (ROOT / 'examples').rglob('*'):
            if path.is_file() and 'sample-vault' not in path.relative_to(ROOT / 'examples').parts:
                out = dest / path.relative_to(ROOT); out.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(path, out)
        for asset_dir in ['assets/svg', 'assets/images']:
            if (ROOT / asset_dir).exists():
                shutil.copytree(ROOT / asset_dir, dest / asset_dir)
        for file in FILES:
            if (ROOT / file).is_file():
                shutil.copy2(ROOT / file, dest / file)
        (dest / 'projects').mkdir()
        shutil.copy2(ROOT / 'projects/README.md', dest / 'projects/README.md')
        (dest / 'INSTALLATION.json').write_text(json.dumps({'private_runtime': True,
            'project_data_copied': False, 'generated_exports_copied': False,
            'native_registration': 'Wrappers included; no global agent registration is performed'}, indent=2) + '\n')
    except Exception:
        # Keep the failed destination for diagnosis and restore the prior active
        # copy without deleting either version.
        failed = dest.with_name(dest.name + '.failed.' + datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%f'))
        dest.rename(failed)
        if backup:
            backup.rename(dest)
        raise
    return {'installed': str(dest), 'backup': str(backup) if backup else None,
            'project_data_copied': False}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__); parser.add_argument('--dest', required=True)
    try:
        print(json.dumps(install(parser.parse_args().dest), indent=2))
    except (ValueError, OSError) as exc:
        raise SystemExit(str(exc))
