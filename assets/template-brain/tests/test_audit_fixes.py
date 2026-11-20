"""Reproduce the six audit failures at their real public boundaries."""
import copy
from datetime import date
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import flow_studio
import package_release


class TimingTests(unittest.TestCase):
    def plan(self, mode='edit'):
        p = json.loads((ROOT / 'examples/production-plan.json').read_text())
        p['assets']['src'] = {'type': 'video', 'status': 'planned', 'duration': 12,
                              'description': 'Synthetic source clip'}
        p['shots'] = [p['shots'][0]]
        p['shots'][0].update(mode=mode, source_video='src', source_in=0, references=[])
        p['target_runtime'] = 8
        return p

    def result(self, plan):
        registry = json.loads((ROOT / 'tests/fixtures/capabilities-2026-11-13.json').read_text())
        return flow_studio.validate(plan, registry, date(2026, 11, 13))

    def test_edit_packet_retains_selected_source_range(self):
        p = self.plan(); p['assets']['src']['duration'] = 20
        first = flow_studio.render(self.result(p))
        p['shots'][0]['source_in'] = 5
        result = self.result(p); second = flow_studio.render(result)
        self.assertTrue(result['valid'], result)
        self.assertIn('Source segment (src): 5s to 13s.', second)
        self.assertIn('Source segment (src): 0s to 8s.', first)

    def test_full_extended_output_has_full_edit_time_and_added_time_cost(self):
        p = self.plan('extend'); p['shots'][0]['edit_duration'] = 20; p['target_runtime'] = 20
        result = self.result(p)
        self.assertTrue(result['valid'], result)
        self.assertEqual(result['runtime'], 20)
        self.assertEqual(result['generated_seconds_all_outputs'], 8)
        self.assertEqual(result['total_estimated_credits'], 24)
        self.assertEqual(result['shots'][0]['output_duration'], 20)

    def test_selected_extension_tail_is_explicit(self):
        p = self.plan('extend'); p['shots'][0]['output_in'] = 12
        result = self.result(p)
        self.assertTrue(result['valid'], result)
        self.assertIn('Use output segment: 12s to 20s.', flow_studio.render(result))

    def test_extension_range_cannot_exceed_full_output(self):
        p = self.plan('extend'); p['shots'][0]['output_in'] = 13
        self.assertFalse(self.result(p)['valid'])


class DistributionTests(unittest.TestCase):
    def test_private_paths_denied_even_as_tracked_git_files(self):
        for value in ['projects/a/brief.md', '.inbox/source.txt', '.history/old.md',
                      'examples/sample-vault/projects/a/brief.md']:
            with self.subTest(value=value):
                self.assertTrue(package_release.should_skip(Path(value)))
        self.assertFalse(package_release.should_skip(Path('projects/README.md')))
        with tempfile.TemporaryDirectory(prefix='flow-git-list-') as tmp:
            root = Path(tmp); (root / '.git').mkdir()
            private = root / 'projects/a/brief.md'; private.parent.mkdir(parents=True); private.write_text('Synthetic private content')
            (root / 'README.md').write_text('Public package description')
            response = subprocess.CompletedProcess([], 0, b'projects/a/brief.md\0README.md\0', b'')
            with patch.object(package_release, 'REPO', root), patch.object(package_release, 'reject_dirty_tracked_files'), patch.object(package_release, 'reject_untracked_files'), patch.object(package_release.subprocess, 'run', return_value=response):
                self.assertEqual(package_release.source_files(), [root / 'README.md'])

    def test_non_git_release_excludes_private_content_and_zip_validation_rejects_it(self):
        with tempfile.TemporaryDirectory(prefix='flow-archive-test-') as tmp:
            root = Path(tmp) / 'source'; root.mkdir(); (root / 'README.md').write_text('Source description')
            for rel in ['projects/a/brief.md', '.inbox/source.txt']:
                p = root / rel; p.parent.mkdir(parents=True, exist_ok=True); p.write_text('Synthetic private content')
            (root / 'projects/README.md').write_text('Public project instructions')
            target = root / 'dist/source.zip'; target.parent.mkdir()
            with patch.object(package_release, 'REPO', root):
                package_release.build_source_zip(target, '0.2.1')
                package_release.validate_zip(target)
            with zipfile.ZipFile(target) as z:
                self.assertEqual(set(z.namelist()), {'google-flow-brain-v0.2.1/README.md', 'google-flow-brain-v0.2.1/projects/README.md'})
            with zipfile.ZipFile(target, 'a') as z:
                z.writestr('google-flow-brain-v0.2.1/projects/a/brief.md', 'Synthetic private content')
            with self.assertRaises(SystemExit):
                package_release.validate_zip(target)

    def test_public_sanitizer_removes_canonical_ledger_and_private_paths(self):
        if not shutil.which('node') or not (ROOT / 'site/scripts/sanitize-public.mjs').is_file():
            self.skipTest('The optional public site sanitizer is tested in the full source pack with Node')
        with tempfile.TemporaryDirectory(prefix='flow-public-test-') as tmp:
            root = Path(tmp); scripts = root / 'site/scripts'; scripts.mkdir(parents=True)
            shutil.copy2(ROOT / 'distribution-policy.json', root / 'distribution-policy.json')
            shutil.copy2(ROOT / 'site/scripts/sanitize-public.mjs', scripts / 'sanitize-public.mjs')
            public = root / 'site/public'
            for rel in ['references/claim-ledger.json', 'projects/private/data.json', '.inbox/capture.json', 'keep.json']:
                p = public / rel; p.parent.mkdir(parents=True, exist_ok=True); p.write_text('{}')
            p = subprocess.run(['node', str(scripts / 'sanitize-public.mjs')], capture_output=True, text=True)
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            self.assertEqual([p.relative_to(public).as_posix() for p in public.rglob('*') if p.is_file()], ['keep.json'])

    def test_cli_preserves_caller_paths(self):
        with tempfile.TemporaryDirectory(prefix='flow-caller-test-') as tmp:
            caller = Path(tmp); shutil.copy2(ROOT / 'examples/production-plan.json', caller / 'plan.json')
            env = os.environ.copy(); env['PYTHONPATH'] = str(ROOT)
            p = subprocess.run([sys.executable, '-B', '-m', 'google_flow_brain', 'preflight', 'plan.json'], cwd=caller, env=env, capture_output=True, text=True)
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            self.assertTrue(json.loads(p.stdout)['valid'])
            p = subprocess.run([sys.executable, '-B', '-m', 'google_flow_brain', 'project', 'init', 'audit-film', '--brief', 'Synthetic test brief', '--workspace', 'scratch'], cwd=caller, env=env, capture_output=True, text=True)
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            self.assertTrue((caller / 'scratch/audit-film/project.json').is_file())


if __name__ == '__main__':
    unittest.main()
