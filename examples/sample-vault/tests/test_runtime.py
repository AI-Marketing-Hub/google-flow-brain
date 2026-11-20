#!/usr/bin/env python3
"""Test the delivered runtime's documented offline commands."""
import json
import shutil
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def run(*args):
    proc = subprocess.run([sys.executable, '-B', *args], cwd=ROOT, capture_output=True, text=True)
    if proc.returncode:
        raise AssertionError(proc.stdout + proc.stderr)
    return proc.stdout


def main():
    run('-m', 'unittest', 'discover', '-s', 'tests', '-p', 'test_flow_studio.py')
    run('-m', 'unittest', 'discover', '-s', 'tests', '-p', 'test_repairs.py')
    run('-m', 'unittest', 'discover', '-s', 'tests', '-p', 'test_audit_fixes.py')
    run('-m', 'unittest', 'discover', '-s', 'tests', '-p', 'test_operator.py')
    run('-m', 'unittest', 'discover', '-s', 'tests', '-p', 'test_reconciliation.py')
    run('-m', 'unittest', 'discover', '-s', 'tests', '-p', 'test_flow_playwriter.py')
    if shutil.which('node'):
        result = subprocess.run(['node', 'tests/test_browser_actions.js'], cwd=ROOT, capture_output=True, text=True)
        assert result.returncode == 0, result.stdout + result.stderr
    else:
        print('Node mock-browser tests skipped: Node is unavailable')
    assert json.loads(run('scripts/flow_operator.py', 'validate'))['passed']
    assert 'runtime' in json.loads(run('scripts/flow_operator.py', 'coverage'))
    assert json.loads(run('scripts/brain_health.py'))['passed']
    assert json.loads(run('scripts/verify_flow_pack.py'))['passed']
    assert json.loads(run('scripts/evaluate_agent_cases.py'))['passed']
    assert json.loads(run('scripts/check_local_links.py'))['passed']
    packet = run('scripts/flow_studio.py', 'examples/production-plan.json', '--format', 'markdown')
    assert '16:9' in packet and '720p' in packet and 'Account quote: unknown' in packet
    assert json.loads(run('scripts/review_clip.py', 'examples/review-empty.json'))['score'] is None
    print('Delivered runtime passed: domain regressions, graph, evidence integrity, packet and incomplete-review commands')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
