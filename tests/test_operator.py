"""Offline operator knowledge and non-authorizing packet regressions."""
from datetime import date
import hashlib
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import flow_operator
import flow_studio
import package_release


class OperatorTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='flow-operator-tests-')
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        for name in ['references/operator', '.raw/sources']:
            shutil.copytree(ROOT / name, self.root / name)
        for name in ['.raw/.manifest.json', 'references/source-ledger.json', 'scripts/flow_browser_actions.js', 'scripts/flow_reconcile.py', 'schemas/operator-approval.schema.json']:
            (self.root / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / name, self.root / name)

    def edit(self, file, mutation):
        path = self.root / 'references/operator' / file
        data = json.loads(path.read_text()); mutation(data)
        path.write_text(json.dumps(data))

    def check(self):
        return flow_operator.validate_resources(self.root, date(2026, 11, 13))

    def test_current_registry_and_all_evidence_types(self):
        result = self.check()
        self.assertTrue(result['passed'], result)
        self.assertEqual(result['counts'], {'controls': 313, 'shortcuts': 29, 'tools': 73})
        self.assertFalse(result['browser_executed_by_this_check'])

    def test_dangling_source_fails(self):
        self.edit('ui-controls.json', lambda d: d['items'][0].update(source_ids=['nonexistent']))
        self.assertFalse(self.check()['passed'])

    def test_missing_field_note_label_fails(self):
        self.edit('ui-controls.json', lambda d: d['items'][-1].update(observed_labels=['invented retained label']))
        self.assertFalse(self.check()['passed'])

    def test_capture_path_escape_fails(self):
        self.edit('ui-controls.json', lambda d: d.update(evidence_captures=['../outside.json']))
        self.assertFalse(self.check()['passed'])

    def test_unstable_selectors_fail(self):
        for label in ['mat-button-17', 'button.nth(1)']:
            self.edit('ui-controls.json', lambda d: d['items'][0]['selector'].update(name=label))
            self.assertFalse(self.check()['passed'])

    def test_unknown_cost_cannot_be_zero(self):
        self.edit('tools-catalog.json', lambda d: d['items'][0]['cost'].update(status='unknown', credits=0))
        self.assertFalse(self.check()['passed'])

    def test_effectful_control_cannot_be_automatic(self):
        self.edit('ui-controls.json', lambda d: d['items'][0].update(impact='credit-spend', allow_unapproved_action=True))
        self.assertFalse(self.check()['passed'])

    def test_expiry_and_gate_types_fail(self):
        self.assertFalse(flow_operator.validate_resources(self.root, date(2026, 11, 21))['passed'])
        self.edit('runtime-status.json', lambda d: d.update(live_input_enabled='false'))
        self.assertFalse(self.check()['passed'])

    def test_input_lookup_cannot_override_runtime_block(self):
        def change(data):
            next(row for row in data['items'] if row['impact'] == 'draft-input')['allow_unapproved_action'] = True
        self.edit('ui-controls.json', change)
        self.assertFalse(self.check()['passed'])

    def test_lookup_is_bounded_and_coverage_exposes_block(self):
        found = flow_operator.find('button', 'controls', self.root, 2)
        self.assertEqual(len(found['returned']), 2)
        self.assertTrue(found['truncated'])
        coverage = flow_operator.coverage(self.root)
        self.assertFalse(coverage['all_flow_controls_verified'])
        self.assertFalse(coverage['runtime']['live_input_enabled'])
        self.assertFalse(coverage['runtime']['live_dispatch_enabled'])
        self.assertEqual(coverage['tools']['invocation_status'], {'not-tested': 73})

    def test_js_scan_exception_is_bound_to_exact_archived_bytes(self):
        rel = '.raw/upstream/crisng95__flowkit/extension/background.js'
        if not (ROOT / rel).is_file():
            self.skipTest('archived bytes withheld from this distribution (references/withheld-raw.json)')
        data = (ROOT / rel).read_bytes()
        package_release.scan_bytes(data, 'source/' + rel, '.js')
        for value, label in [(data + b'\n// modified', 'source/' + rel), (data, 'source/scripts/other.js')]:
            with self.assertRaises(SystemExit):
                package_release.scan_bytes(value, label, '.js')

    def test_wrong_semantic_role_is_not_supported_by_matching_label(self):
        self.edit('ui-controls.json', lambda d: d['items'][0]['selector'].update(role='textbox'))
        self.assertFalse(self.check()['passed'])

    def test_observation_cannot_be_promoted_to_action_test(self):
        self.edit('ui-controls.json', lambda d: d['items'][0].update(status='tested'))
        self.assertFalse(self.check()['passed'])

    def test_tampered_capture_cannot_pass_standalone_validation(self):
        p=self.root / '.raw/sources/2026-11-13-flow-operator-ui.json'
        p.write_text(p.read_text() + ' ')
        self.assertFalse(self.check()['passed'])

    def test_selector_name_must_match_observed_evidence(self):
        self.edit('ui-controls.json', lambda d: d['items'][0]['selector'].update(name='Invented selector not present'))
        self.assertFalse(self.check()['passed'])

    def test_selector_pattern_must_match_retained_labels(self):
        def change(data):
            row = next(r for r in data['items'] if 'name_pattern' in r['selector'])
            row['selector']['name_pattern'] = '^invented$'
        self.edit('ui-controls.json', change)
        self.assertFalse(self.check()['passed'])

    def test_prompt_reuse_and_frame_swap_preserve_input_block(self):
        rows=flow_operator.read(self.root,'ui-controls.json')['items']
        selected=[row for row in rows if any(label in {'Reuse prompt','Swap first and last frames'} for label in row['observed_labels'])]
        self.assertTrue(selected)
        for row in selected:
            self.assertEqual(row['impact'],'draft-input')
            self.assertFalse(row['allow_unapproved_action'])
            self.assertTrue(row['blocked_by_runtime_status'])

    def test_invented_selector_cannot_hide_among_valid_observed_labels(self):
        def change(data):
            data['items'][0]['selector']['name']='Invented selector'
            data['items'][0]['observed_labels'].append('Invented selector')
        self.edit('ui-controls.json',change)
        self.assertFalse(self.check()['passed'])

    def test_nameless_selector_is_rejected(self):
        self.edit('ui-controls.json',lambda data:data['items'][0]['selector'].pop('name'))
        self.assertFalse(self.check()['passed'])

    def test_guarded_workflow_control_families_are_not_automatic(self):
        rows=flow_operator.read(self.root,'ui-controls.json')['items']
        names={'Add to prompt','Start','End','Clear all filters','Done editing','Done editing scene','Try Pocket Studio','Add from project'}
        selected=[row for row in rows if row['name'] in names or row['id'].startswith(('model-menu-menuitem-','character-builder-empty-button-the-','ingredient-picker-ready-option-project-asset-'))]
        self.assertGreaterEqual(len(selected),20)
        for row in selected:
            self.assertFalse(row['allow_unapproved_action'],row['id'])
            self.assertIn(row['impact'],{'draft-input','unknown','account-write'})
        result=flow_operator.find('Add to prompt','controls',self.root)
        self.assertFalse(result['runtime']['live_input_enabled'])

    def test_draft_binds_real_bytes_but_grants_no_authority(self):
        project = self.root / 'project'; project.mkdir()
        plan = json.loads((ROOT / 'examples/production-plan.json').read_text())
        plan['shots'] = [plan['shots'][0]]
        plan['target_runtime'] = 8
        shot = plan['shots'][0]
        shot.update(id='S01', mode='references', model='omni-flash-1.2', duration=8, references=['seed'], outputs=1)
        asset = project / 'seed.png'; asset.write_bytes(b'synthetic test asset')
        plan['assets']['seed'].update(status='ready', file='seed.png', sha256=hashlib.sha256(asset.read_bytes()).hexdigest())
        (project / 'production-plan.json').write_text(json.dumps(plan))
        result = flow_studio.validate(plan, flow_studio.load_json(flow_studio.REGISTRY))
        self.assertTrue(result['valid'], result)
        (project / 'preflight.json').write_text(json.dumps(result))
        (project / 'prompts').mkdir(); (project / 'prompts/S01.txt').write_text(shot['prompt'] + '\n\nSound: ' + shot['audio'])
        packet = flow_operator.draft_approval(project, 'https://flow.google.com/project/00000000-0000-0000-0000-000000000000')
        self.assertEqual(packet['status'], 'draft')
        self.assertEqual(packet['authority'], 'not-approved')
        self.assertIsNone(packet['shots'][0]['quoted_credits'])
        self.assertIsNone(packet['shots'][0]['references'][0]['native_media_id'])
        self.assertEqual(packet['shots'][0]['prompt_sha256'], hashlib.sha256((project / 'prompts/S01.txt').read_bytes()).hexdigest())
        prompt_path = project / 'prompts/S01.txt'
        prompt_path.write_text('A prompt unrelated to the approved plan')
        with self.assertRaisesRegex(ValueError, 'prompt differs'):
            flow_operator.draft_approval(project, packet['project_url'])
        prompt_path.write_text(shot['prompt'] + '\n\nSound: ' + shot['audio'])
        for name in ['production-plan.json', 'preflight.json']:
            source = project / name
            original = source.read_bytes()
            external = self.root / ('outside-' + name)
            external.write_bytes(original)
            source.unlink(); source.symlink_to(external)
            with self.assertRaisesRegex(ValueError, 'escapes project'):
                flow_operator.draft_approval(project, packet['project_url'])
            source.unlink(); source.write_bytes(original)
        (project / 'prompts/S01.txt').unlink(); (project / 'prompts/S01.txt').symlink_to(ROOT / 'README.md')
        with self.assertRaises(ValueError):
            flow_operator.draft_approval(project, packet['project_url'])


if __name__ == '__main__':
    unittest.main()
