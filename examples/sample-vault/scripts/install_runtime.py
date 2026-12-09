#!/usr/bin/env python3
"""Copy a private Flow runtime without projects or generated vault duplication."""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import shutil
import sys

ROOT = Path(__file__).resolve().parents[1]
TREES = ['wiki', '.obsidian', '_templates', '_attachments', 'skills', 'agents', 'scripts',
         'references', 'docs', 'licenses', 'schemas', 'specs', 'templates', 'tests', '.codex',
         '.claude', '.claude-plugin', 'google_flow_brain', '.raw']
FILES = ['SKILL.md', 'AGENTS.md', 'CLAUDE.md', 'GEMINI.md', 'CODEX.md', 'README.md', 'START HERE.md',
         'CONTINUE.md', 'LICENSE', 'CHANGELOG.md', 'THIRD_PARTY_NOTICES.md', 'RELEASE_CHECKLIST.md',
         'PUBLISHING_NOTICE.md', 'shipping-rules.md', 'Flow Studio.canvas', 'pyproject.toml',
         'install.cmd', 'install.sh', 'uninstall.sh', '.gitignore', 'setup.py', 'distribution-policy.json']
TARGETS = {
    'codex': '.codex/skills',
    'claude': '.claude/skills',
    'agents': '.agents/skills',
    'antigravity': '.gemini/config/skills',
    'openclaw': '.openclaw/skills',
    'portable': '.agent-skills',
    'gemini': '.gemini',
}
GEMINI_START = b'<!-- google-flow-brain-install:start -->'
GEMINI_END = b'<!-- google-flow-brain-install:end -->'
GEMINI_MANAGED = re.compile(rb'^' + GEMINI_START + rb'\r?\n.*?^' + GEMINI_END + rb'(?:\r?\n|$)', re.M | re.S)


def saved_path(path, label):
    stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%f')
    return path.with_name(f'{path.name}.{label}.{stamp}')


def install(destination):
    dest = Path(destination).expanduser().resolve()
    if dest == ROOT or dest in ROOT.parents or ROOT in dest.parents:
        raise ValueError('Installation must use a separate runtime folder')
    backup = None
    if dest.exists():
        backup = saved_path(dest, 'backup')
        dest.rename(backup)
    try:
        dest.mkdir(parents=True, mode=0o700)
    except OSError:
        if backup:
            backup.rename(dest)
        raise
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
        if os.name != 'nt':
            for directory, _, files in os.walk(dest):
                path = Path(directory)
                path.chmod(path.stat().st_mode & ~0o077)
                for name in files:
                    file = path / name
                    file.chmod(file.stat().st_mode & ~0o077)
    except Exception:
        # Keep the failed destination for diagnosis and restore the prior active
        # copy without deleting either version.
        failed = saved_path(dest, 'failed')
        dest.rename(failed)
        if backup:
            backup.rename(dest)
        raise
    return {'installed': str(dest), 'backup': str(backup) if backup else None,
            'project_data_copied': False}


def uninstall(dest):
    if not dest.is_dir():
        print(f'Google Flow Studio Brain is not installed at {dest}')
        return
    resolved = dest.resolve()
    if resolved == ROOT or resolved in ROOT.parents:
        raise ValueError('Run the uninstaller from a separate checkout')
    backup = saved_path(dest, 'removed')
    dest.rename(backup)
    print(f'Removed active installation; preserved backup at {backup}')


def update_gemini_loader(loader, remove):
    exists = loader.is_file()
    content = loader.read_bytes() if exists else b''
    newline = b'\r\n' if b'\r\n' in content else b'\n'
    block = newline.join((GEMINI_START, b'@./google-flow-brain/GEMINI.md', GEMINI_END, b''))
    if GEMINI_MANAGED.search(content):
        updated = GEMINI_MANAGED.sub(b'' if remove else block, content)
    elif remove:
        return
    else:
        separator = newline if content and not content.endswith(b'\n') else b''
        updated = content + separator + block
    if updated == content:
        return
    if exists:
        shutil.copy2(loader, saved_path(loader, 'backup'))
    if updated:
        loader.write_bytes(updated)
    else:
        loader.unlink()
    print(f'Google Flow Studio Brain Gemini loader updated at {loader}')


def main():
    parser = argparse.ArgumentParser(
        description='Install or uninstall the Google Flow Studio Brain skill surface.',
        epilog='Set GOOGLE_FLOW_BRAIN_INSTALL_HOME to use a different home directory.',
    )
    parser.add_argument('--target', choices=(*TARGETS, 'custom', 'all'), default='claude', help='default: claude')
    parser.add_argument('--path', metavar='DIR', help='skill root for --target custom')
    parser.add_argument('--uninstall', action='store_true', help='remove the active copy and keep a backup')
    args = parser.parse_args()
    if sys.version_info < (3, 11):
        parser.exit(1, 'ERROR: Python 3.11 or newer is required; set PYTHON_BIN.\n')
    target = args.target
    if target == 'custom' and not args.path:
        parser.error('--target custom requires --path')
    home = Path(os.environ.get('GOOGLE_FLOW_BRAIN_INSTALL_HOME') or Path.home()).expanduser()
    for name in TARGETS if target == 'all' else (target,):
        parent = Path(args.path).expanduser() if name == 'custom' else home / TARGETS[name]
        dest = parent / 'google-flow-brain'
        if args.uninstall:
            uninstall(dest)
        else:
            result = install(dest)
            print(f"Google Flow Studio Brain installed to {result['installed']}")
        if name == 'gemini':
            update_gemini_loader(parent / 'GEMINI.md', args.uninstall)


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError) as exc:
        raise SystemExit(str(exc))
