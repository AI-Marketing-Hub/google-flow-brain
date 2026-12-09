#!/usr/bin/env python3
"""Exercise the platform installer against disposable homes and skill roots."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
TARGET_ROOTS = (
    '.claude/skills', '.codex/skills', '.agents/skills', '.gemini/config/skills',
    '.openclaw/skills', '.agent-skills', '.gemini',
)


def main():
    shell = sys.argv[1] if len(sys.argv) > 1 else None
    windows = os.name == 'nt' and shell is None
    if windows:
        install = [os.environ['COMSPEC'], '/d', '/c', 'install.cmd']
        uninstall = [*install, '--uninstall']
    else:
        prefix = [shell] if shell else []
        install = [*prefix, './install.sh']
        uninstall = [*prefix, './uninstall.sh']
    with tempfile.TemporaryDirectory(prefix='flow install ') as tmp:
        temp = Path(tmp)
        home = temp / 'test home'
        env = {**os.environ, 'GOOGLE_FLOW_BRAIN_INSTALL_HOME': str(home)}
        if windows:
            env.pop('PYTHON_BIN', None)
        else:
            env['PYTHON_BIN'] = sys.executable.replace('\\', '/')

        def run(command, *args, cwd=ROOT, code=0):
            proc = subprocess.run([*command, *args], cwd=cwd, env=env, capture_output=True,
                                  encoding='utf-8', errors='replace')
            assert proc.returncode == code, proc.stdout + proc.stderr
            return proc.stdout + proc.stderr

        assert '--target' in run(install, '--help')
        assert 'requires --path' in run(install, '--target', 'custom', code=2)
        assert 'invalid choice' in run(install, '--target', 'unknown', code=2)
        run(install)
        default = home / '.claude/skills/google-flow-brain'
        assert (default / 'SKILL.md').is_file()
        if os.name != 'nt':
            assert not default.stat().st_mode & 0o077
            assert not (default / 'SKILL.md').stat().st_mode & 0o077
        if windows:
            env['PYTHON_BIN'] = sys.executable
        custom = temp / 'custom root !'
        args = ('--target', 'custom', '--path', str(custom))
        installed = custom / 'google-flow-brain'
        run(install, *args)
        assert len(list((installed / 'skills').glob('*/SKILL.md'))) == 9
        assert (installed / 'install.cmd').is_file()
        assert {p.name for p in (installed / 'projects').iterdir()} == {'README.md'}
        assert not (installed / 'assets/template-brain').exists()
        verify = [sys.executable, '-B', '-X', 'utf8', 'scripts/verify_flow_pack.py', '--as-of', '2026-12-09']
        run(verify, cwd=installed)
        (installed / 'sentinel.txt').write_text('keep local changes')
        run(install, *args)
        backup, = custom.glob('google-flow-brain.backup.*')
        assert (backup / 'sentinel.txt').read_text() == 'keep local changes'
        assert not (installed / 'sentinel.txt').exists()
        nested = temp / 'other skill root'
        run(install, '--target', 'custom', '--path', str(nested), cwd=installed)
        assert (nested / 'google-flow-brain/SKILL.md').is_file()
        run(verify, cwd=nested / 'google-flow-brain')
        run(uninstall, *args)
        removed, = custom.glob('google-flow-brain.removed.*')
        assert (removed / 'SKILL.md').is_file() and not installed.exists()
        assert 'not installed' in run(uninstall, *args)

        loader = home / '.gemini/GEMINI.md'
        loader.parent.mkdir()
        settings = b'# Personal settings\r\n\r\nKeep this text.\r\n'
        loader.write_bytes(settings)
        run(install, '--target', 'all')
        assert all((home / root / 'google-flow-brain/SKILL.md').is_file() for root in TARGET_ROOTS)
        run(install, '--target', 'gemini')
        assert loader.read_bytes() == settings + (
            b'<!-- google-flow-brain-install:start -->\r\n'
            b'@./google-flow-brain/GEMINI.md\r\n'
            b'<!-- google-flow-brain-install:end -->\r\n'
        )
        run(uninstall, '--target', 'all')
        assert not any((home / root / 'google-flow-brain').exists() for root in TARGET_ROOTS)
        assert loader.read_bytes() == settings
        assert any(backup.read_bytes() == settings for backup in loader.parent.glob('GEMINI.md.backup.*'))
        loader.unlink()
        run(install, '--target', 'gemini')
        assert loader.is_file()
        run(uninstall, '--target', 'gemini')
        assert not loader.exists()
        if windows:
            env.pop('PYTHON_BIN')
            # Put only python.exe's directory on PATH to exercise the fallback without py.exe.
            env['PATH'] = str(Path(sys.executable).parent)
            assert '--target' in run(install, '--help')
            env['PATH'] = str(temp)
            assert 'Python 3.11 or newer is required' in run(install, '--help', code=1)
    platform = 'Windows CMD' if windows else 'Bash'
    print(f'{platform} installer passed: default, custom, all, reinstall, uninstall, and Gemini loader')


if __name__ == '__main__':
    main()
