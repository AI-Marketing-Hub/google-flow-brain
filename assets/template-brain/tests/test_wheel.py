#!/usr/bin/env python3
"""Build and execute the actual wheel offline in a disposable installation."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]


def main():
    with tempfile.TemporaryDirectory(prefix='flow-wheel-test-') as tmp:
        tmp = Path(tmp); source = tmp / 'source'
        shutil.copytree(ROOT, source, ignore=shutil.ignore_patterns('template-brain', 'sample-vault',
            '__pycache__', '*.pyc', 'projects', '.inbox', '.history', '_runtime', 'build', 'dist', '*.egg-info', 'node_modules', '.quartz'))
        (source / 'projects').mkdir(); shutil.copy2(ROOT / 'projects/README.md', source / 'projects/README.md')
        (source / 'projects/private').mkdir(); (source / 'projects/private/private.txt').write_text('Synthetic private fixture')
        (source / '.inbox').mkdir(); (source / '.inbox/private.txt').write_text('Synthetic private fixture')
        env = os.environ.copy(); env.update(PIP_NO_INDEX='1', PIP_DISABLE_PIP_VERSION_CHECK='1')
        p = subprocess.run([sys.executable, '-B', '-m', 'pip', 'wheel', '--no-deps', '--no-build-isolation',
                           '--wheel-dir', str(tmp / 'wheels'), '.'], cwd=source, env=env, capture_output=True, text=True)
        assert p.returncode == 0, p.stdout + p.stderr
        target = tmp / 'installed'; target.mkdir()
        with zipfile.ZipFile(next((tmp / 'wheels').glob('*.whl'))) as archive:
            assert not any('private.txt' in name for name in archive.namelist())
            assert any(name.endswith('/scripts/flow_browser_actions.js') for name in archive.namelist())
            archive.extractall(target)
        env['PYTHONPATH'] = str(target)
        caller = tmp / 'caller'; caller.mkdir(); shutil.copy2(ROOT / 'examples/production-plan.json', caller / 'plan.json')
        for args in [['health'], ['verify'], ['preflight', 'plan.json'], ['operator', 'validate'], ['operator', 'coverage']]:
            p = subprocess.run([sys.executable, '-B', '-m', 'google_flow_brain', *args], cwd=caller,
                               env=env, capture_output=True, text=True)
            assert p.returncode == 0, p.stdout + p.stderr
            r = json.loads(p.stdout); assert r.get('passed', r.get('valid', 'runtime' in r)), r
    print(json.dumps({'passed': True, 'evidence': 'offline-real-wheel',
                      'commands': ['health', 'verify', 'preflight caller-relative plan', 'operator validate', 'operator coverage'], 'private_data_excluded': True}))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
