#!/usr/bin/env python3
"""Offline source integration and disposable installation checks."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def run(*args, cwd=ROOT):
    proc = subprocess.run([sys.executable, '-B', *args], cwd=cwd, text=True, capture_output=True)
    if proc.returncode:
        raise AssertionError(proc.stdout + proc.stderr)
    return proc.stdout


def tree_hashes(path):
    return {p.relative_to(path).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in path.rglob('*') if p.is_file() and '__pycache__' not in p.parts}


def main():
    raw_before = tree_hashes(ROOT / '.raw')
    run('tests/test_runtime.py')
    run('tests/test_wheel.py')
    canon_before = tree_hashes(ROOT / 'references/canon')
    wiki_before = tree_hashes(ROOT / 'wiki')
    preview = json.loads(run('scripts/synthesize_brain.py', '--vault', str(ROOT)))
    assert not preview['writes_to_canonical']
    assert canon_before == tree_hashes(ROOT / 'references/canon')
    assert wiki_before == tree_hashes(ROOT / 'wiki')
    with tempfile.TemporaryDirectory(prefix='flow-pipeline-') as tmp:
        tmp = Path(tmp)
        malformed = tmp / 'malformed.json'
        malformed.write_text('{invalid')
        rejected = subprocess.run([sys.executable, '-B', 'scripts/flow_studio.py', str(malformed)],
                                  cwd=ROOT, capture_output=True, text=True)
        assert rejected.returncode == 1 and not json.loads(rejected.stdout)['valid']
        run('scripts/build_demo_vault.py', '--out', str(tmp / 'first'))
        run('scripts/build_demo_vault.py', '--out', str(tmp / 'second'))
        assert tree_hashes(tmp / 'first') == tree_hashes(tmp / 'second')
        fixture = ROOT / 'tests/fixtures/sample-vault.sha256'
        fixture_checked = fixture.exists()
        if fixture.exists():
            expected = {line.split('  ', 1)[1]: line.split('  ', 1)[0]
                        for line in fixture.read_text().splitlines()}
            withheld_file = ROOT / 'references/withheld-raw.json'
            withheld = json.loads(withheld_file.read_text())['files'] if withheld_file.exists() else []
            for row in withheld:
                if not (ROOT / row['path']).exists():
                    expected.pop(row['path'], None)
            assert tree_hashes(tmp / 'first') == expected, 'export differs from retained fixture hashes'
        assert json.loads(run('scripts/brain_health.py', '--vault', str(tmp / 'first')))['passed']
        assert json.loads(run('scripts/verify_flow_pack.py', '--vault', str(tmp / 'first')))['passed']
        assert json.loads(run('scripts/check_local_links.py', '--vault', str(tmp / 'first')))['passed']
        run('scripts/scaffold_vault.py', '--client', 'snapshot', '--owner', 'Synthetic owner', '--out-dir', str(tmp))
        snapshot = tmp / 'snapshot'
        assert raw_before == tree_hashes(snapshot / '.raw'), 'new-vault reset the source inventory'
        assert json.loads(run('scripts/verify_flow_pack.py', '--vault', str(snapshot)))['passed']
        # Install only into disposable custom roots and preserve prior copies.
        install_root = tmp / 'installed'
        for iteration in range(2):
            proc = subprocess.run(['bash', 'install.sh', '--target', 'custom', '--path', str(install_root)],
                                  cwd=ROOT, capture_output=True, text=True)
            assert proc.returncode == 0, proc.stdout + proc.stderr
            installed = install_root / 'google-flow-brain'
            assert len(list((installed / 'skills').glob('*/SKILL.md'))) == 9
            assert (installed / 'install.sh').is_file()
            assert {p.name for p in (installed / 'projects').iterdir()} == {'README.md'}
            assert not (installed / 'assets/template-brain').exists()
            run('tests/test_runtime.py', cwd=installed)
            if iteration == 0:
                (installed / 'sentinel.txt').write_text('preserve previous installation')
        backups = list(install_root.glob('google-flow-brain.backup.*'))
        assert len(backups) == 1 and (backups[0] / 'sentinel.txt').is_file()
        # Exercise the installer shipped inside the installed copy as well.
        proc = subprocess.run(['bash', 'install.sh', '--target', 'custom', '--path', str(tmp / 'nested-install')],
                              cwd=installed, capture_output=True, text=True)
        assert proc.returncode == 0, proc.stdout + proc.stderr
        run('tests/test_runtime.py', cwd=tmp / 'nested-install/google-flow-brain')
    assert raw_before == tree_hashes(ROOT / '.raw'), 'tests changed immutable research'
    print(json.dumps({'passed': True, 'evidence_class': 'offline-local-and-disposable-install',
          'checks': ['domain-regressions', 'frozen-task-contracts', 'nonmutating-synthesis',
                     'deterministic-exports', 'self-contained-export',
                     'new-vault-source-inventory', 'installer-replacement-backup',
                     'installed-runtime', 'installed-installer', 'immutable-raw-evidence'],
          'retained_export_fixture_checked': fixture_checked,
          'provider_calls': 0, 'global_installs': 0}))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
