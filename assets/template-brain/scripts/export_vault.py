#!/usr/bin/env python3
"""Export the canonical Flow vault. Never uses a prior export as input."""
from pathlib import Path
import json
import shutil

ROOT = Path(__file__).resolve().parents[1]
DIRECTORIES = ['wiki', '.obsidian', '_templates', '_attachments', 'skills', 'agents',
               'templates', '.codex', '.claude', '.raw', 'scripts', 'licenses', 'schemas', 'specs',
               'google_flow_brain', 'tests']
ROOT_FILES = ['CODEX.md', 'CONTINUE.md', 'shipping-rules.md', 'SKILL.md', 'AGENTS.md',
              'CLAUDE.md', 'GEMINI.md', 'install.cmd', 'install.sh', 'uninstall.sh', 'pyproject.toml', 'LICENSE',
              'THIRD_PARTY_NOTICES.md', 'PUBLISHING_NOTICE.md', 'CHANGELOG.md', 'RELEASE_CHECKLIST.md',
              'distribution-policy.json', 'setup.py', 'README.md', 'START HERE.md', '.gitignore']
VOLATILE = {'verification.json', 'pack-verification.json', 'pipeline-verification.json',
            'domain-tests.json', 'skill-validation.json', 'link-verification.json',
            'negative-evidence.json', 'agent-behavior-results.json'}


def references_to_export():
    return [p for p in (ROOT / 'references').rglob('*') if p.is_file()
            and p.name not in VOLATILE and not p.name.startswith('brainstein-')
            and 'reports' not in p.relative_to(ROOT / 'references').parts]


def copy_payload(out, include_fixture=False):
    """Copy the explicit portable runtime, excluding projects and prior builds."""
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    excluded = ['__pycache__', '*.pyc', '.history', '_runtime']
    if not include_fixture:
        excluded.append('sample-vault.sha256')
    ignore = shutil.ignore_patterns(*excluded)
    for name in DIRECTORIES:
        if (ROOT / name).is_dir():
            shutil.copytree(ROOT / name, out / name, ignore=ignore)
    for path in references_to_export():
        target = out / path.relative_to(ROOT)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, target)
    (out / 'references/verification.json').write_text(json.dumps({
        'scope': 'distribution snapshot',
        'current_tree_verified': False,
        'instructions': 'Run scripts/brain_health.py and scripts/verify_flow_pack.py in this snapshot. Full build and portable-lint reports belong to the canonical package.',
        'account_verified': False, 'video_generated': False, 'human_accepted': False
    }, indent=2) + '\n', encoding='utf-8', newline='\n')
    for path in (ROOT / 'docs').glob('*.md'):
        (out / 'docs').mkdir(exist_ok=True)
        shutil.copy2(path, out / 'docs' / path.name)
    for path in (ROOT / 'examples').rglob('*'):
        if path.is_file() and 'sample-vault' not in path.relative_to(ROOT / 'examples').parts:
            target = out / path.relative_to(ROOT)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, target)
    for name in ROOT_FILES:
        if (ROOT / name).is_file():
            shutil.copy2(ROOT / name, out / name)
    (out / 'projects').mkdir(exist_ok=True)
    shutil.copy2(ROOT / 'projects/README.md', out / 'projects/README.md')
    if (ROOT / '.claude-plugin').is_dir():
        shutil.copytree(ROOT / '.claude-plugin', out / '.claude-plugin')


def export_vault(out, replace_generated=False):
    out = Path(out).resolve()
    allowed_internal = {ROOT / 'assets/template-brain', ROOT / 'examples/sample-vault'}
    if out == ROOT or (out in ROOT.parents) or (ROOT in out.parents and out not in allowed_internal):
        raise ValueError('Export must use a declared generated folder or a separate output directory')
    if out.exists():
        marker = out / '.flow-export-generated'
        legacy_demo = out / '.flow-demo-generated'
        if not replace_generated or not (marker.is_file() or legacy_demo.is_file()):
            raise ValueError('Refusing to replace an existing folder without a generated-export marker')
        shutil.rmtree(out)
    copy_payload(out)
    (out / '.flow-export-generated').write_text('Generated snapshot of the canonical package root. Never edit as an independent knowledge source.\n', encoding='utf-8', newline='\n')
    (out / 'README.md').write_text(
        '# Google Flow generated vault\n\n'
        'Open wiki/index.md and read agents/flow-studio.md. This private snapshot includes the source ledger and raw evidence. It excludes private projects and live verification reports. The original package root owns curated knowledge.\n\n'
        '## Quick start\n\n'
        'With Python 3.11 or newer, run `.\\install.cmd` in PowerShell or Command Prompt on Windows, or `./install.sh` on macOS or Linux. The default target is Claude Code. Run the installer with `--help` for other targets and uninstall options.\n',
        encoding='utf-8', newline='\n',
    )
    (out / 'START HERE.md').write_text('# Start here\n\nRead wiki/index.md, SKILL.md, and agents/flow-studio.md. This is a generated snapshot. Current verification and private projects belong in the canonical full package. No generation or account access is implied.\n', encoding='utf-8', newline='\n')
    return out
