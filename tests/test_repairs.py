"""Regression coverage for the full review's production and integrity findings."""
import copy
from datetime import date
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import brain_health
import flow_project
import flow_studio
import ingest_source
import review_clip
import synthesize_brain
import verify_flow_pack


def fixture(name):
    return json.loads((ROOT / name).read_text())


def tree_hashes(folder):
    return {p.relative_to(folder).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in folder.rglob('*') if p.is_file() and '__pycache__' not in p.parts}


class ProductionRepairTests(unittest.TestCase):
    def setUp(self):
        self.plan = fixture('examples/production-plan.json')
        self.registry = fixture('tests/fixtures/capabilities-2026-11-13.json')

    def result(self):
        return flow_studio.validate(self.plan, self.registry, date(2026, 11, 13))

    def test_packet_retains_execution_settings_and_bindings(self):
        self.plan['assets']['seed'].update(status='ready', file='accepted-seed.png', sha256='a' * 64)
        report = self.result(); text = flow_studio.render(report)
        self.assertTrue(report['valid'])
        for value in ['16:9', '720p', 'accepted-seed.png', 'a' * 64, 'start_frame', 'unknown', 'State in:', 'Retry limit: 0']:
            self.assertIn(value, text)
        self.assertEqual(report['profile'], self.plan['profile'])
        self.assertEqual(report['shots'][1]['state_in'], self.plan['shots'][1]['state_in'])
        self.assertFalse(report['readiness']['file_hashes_verified'])

    def test_planned_assets_never_mean_generation_approval(self):
        report = self.result()
        self.assertEqual(report['readiness']['assets'], 'planned')
        self.assertFalse(report['readiness']['generation_authorized'])
        self.assertFalse(report['execution_enabled'])

    def test_declared_ready_is_not_file_verification(self):
        for key, asset in self.plan['assets'].items():
            asset.update(status='ready', file=key + '.png', sha256='b' * 64)
        report = self.result()
        self.assertEqual(report['readiness']['assets'], 'operator-declared-ready')
        self.assertFalse(report['readiness']['file_hashes_verified'])

    def test_image_only_extension_rejected(self):
        self.plan['shots'][0]['mode'] = 'extend'
        self.assertFalse(self.result()['valid'])

    def test_extension_requires_video_type(self):
        self.plan['shots'][0].update(mode='extend', source_video='seed')
        self.assertFalse(self.result()['valid'])

    def test_extension_prices_added_seconds_and_records_full_duration(self):
        self.plan['assets']['clip'] = {'type': 'video', 'status': 'planned', 'duration': 12,
                                        'description': 'Accepted source clip to be supplied'}
        self.plan['shots'] = [self.plan['shots'][0]]
        self.plan['shots'][0].update(mode='extend', source_video='clip', references=[])
        self.plan['target_runtime'] = 8
        report = self.result()
        self.assertTrue(report['valid'], report)
        self.assertEqual(report['shots'][0]['output_duration'], 20)
        self.assertEqual(report['total_estimated_credits'], 24)

    def test_extension_rejects_four_optional_images(self):
        self.plan['assets']['clip'] = {'type': 'video', 'status': 'planned', 'duration': 8, 'description': 'Source clip'}
        for i in range(4):
            self.plan['assets']['img' + str(i)] = {'type': 'image', 'status': 'planned', 'description': 'Reference'}
        self.plan['shots'][0].update(mode='extend', source_video='clip', references=['img' + str(i) for i in range(4)])
        self.assertFalse(self.result()['valid'])

    def test_edit_cannot_request_missing_source_segment(self):
        self.plan['assets']['clip'] = {'type': 'video', 'status': 'planned', 'duration': 9, 'description': 'Source clip'}
        self.plan['shots'][0].update(mode='edit', source_video='clip', source_in=5)
        self.assertFalse(self.result()['valid'])

    def test_explicit_first_last_roles(self):
        self.plan['shots'][0].update(mode='first-last', references=[], start_frame='seed', end_frame='observatory')
        report = self.result()
        self.assertTrue(report['valid'], report)
        self.assertEqual(report['shots'][0]['bindings']['end_frame'], 'observatory')

    def test_first_frame_rejects_extra_unbound_image(self):
        self.plan['shots'][0]['mode'] = 'first-frame'
        self.assertFalse(self.result()['valid'])

    def test_voice_reference_restricted_to_eligible_mode(self):
        self.plan['assets']['voice'] = {'type': 'audio', 'status': 'planned', 'description': 'Preset voice'}
        self.plan['shots'][0].update(mode='text', references=[], voice_reference='voice')
        self.assertFalse(self.result()['valid'])

    def test_duplicate_dependencies_rejected(self):
        self.plan['shots'][1]['depends_on'] = ['S01', 'S01']
        self.assertFalse(self.result()['valid'])

    def test_nonlist_dependencies_rejected(self):
        self.plan['shots'][1]['depends_on'] = 'S01'
        self.assertFalse(self.result()['valid'])

    def test_missing_plan_is_explicitly_unknown(self):
        del self.plan['profile']['plan']
        report = self.result()
        self.assertTrue(report['valid'])
        self.assertIsNone(report['total_estimated_credits'])
        self.assertIn('Declared plan: unknown', flow_studio.render(report))

    def test_nonboolean_synthetic_rejected(self):
        self.plan['synthetic'] = 'false'
        self.assertFalse(self.result()['valid'])


class ReviewIdentityTests(unittest.TestCase):
    def data(self):
        return {'ratings': {key: 5 for key in review_clip.WEIGHTS}, 'observed': ['video', 'frames', 'audio'],
                'media': {'clip_id': 'synthetic-C01', 'take': 'T02', 'file': 'fixture.mp4', 'sha256': 'c' * 64,
                          'reviewer': 'Synthetic operator record', 'observed_range': [0, 8]}}

    def test_complete_ratings_without_identity_are_incomplete(self):
        data = self.data(); del data['media']
        self.assertIsNone(review_clip.review(data)['score'])

    def test_identity_and_observed_range_survive_summary(self):
        data = self.data(); result = review_clip.review(data)
        self.assertEqual(result['media'], data['media'])
        self.assertTrue(result['identity_complete'])
        self.assertFalse(result['independent_verification'])

    def test_invalid_observation_type_rejected(self):
        data = self.data(); data['observed'] = {'audio': False}
        with self.assertRaises(ValueError):
            review_clip.review(data)

    def test_invalid_time_range_cannot_accept(self):
        data = self.data(); data['media']['observed_range'] = [8, 0]
        self.assertIsNone(review_clip.review(data)['score'])


class BrainContractTests(unittest.TestCase):
    def test_source_staging_does_not_change_curated_or_raw_files(self):
        with tempfile.TemporaryDirectory(prefix='flow-intake-test-') as tmp:
            clone = Path(tmp) / 'pack'
            shutil.copytree(ROOT, clone, ignore=shutil.ignore_patterns('template-brain', 'sample-vault', '__pycache__', 'projects'))
            before = {name: tree_hashes(clone / name) for name in ['wiki', '.raw', 'references']}
            result = ingest_source.stage(clone, ROOT / 'tests/fixtures/sample-source.md')
            again = ingest_source.stage(clone, ROOT / 'tests/fixtures/sample-source.md')
            self.assertEqual(result, again)
            self.assertFalse(result['canonical_changed'])
            self.assertEqual(before, {name: tree_hashes(clone / name) for name in before})
            # Unreviewed captured text must not become owned notes or a prompt.
            (clone / result['staged_path']).write_text('[[Unreviewed target]] ' + chr(0x2014))
            self.assertTrue(brain_health.health(clone)['passed'])
            self.assertTrue(verify_flow_pack.verify(clone, date(2026, 11, 13))['passed'])

    def test_original_raw_baseline_catches_manifest_rewrite(self):
        with tempfile.TemporaryDirectory(prefix='flow-baseline-test-') as tmp:
            clone = Path(tmp) / 'pack'
            shutil.copytree(ROOT, clone, ignore=shutil.ignore_patterns('template-brain', 'sample-vault', '__pycache__', 'projects'))
            path = clone / '.raw/.manifest.json'
            manifest = json.loads(path.read_text())
            row = manifest['sources'][0]
            (clone / row['path']).write_bytes(b'changed source')
            row['sha256'] = hashlib.sha256(b'changed source').hexdigest()
            path.write_text(json.dumps(manifest))
            report = verify_flow_pack.verify(clone, date(2026, 11, 13))
            self.assertTrue(any('original source changed:' in e for e in report['errors']))

    def test_canonical_graph_has_visible_routes(self):
        report = brain_health.health(ROOT)
        self.assertTrue(report['passed'], report)
        self.assertLessEqual(report['max_hops_from_index'], 2)

    def test_source_claim_links_are_reciprocal(self):
        result = verify_flow_pack.verify(ROOT, date(2026, 11, 13))
        self.assertTrue(result['passed'], result)

    def test_frozen_task_routes_cover_every_skill(self):
        catalogue = fixture('references/catalog.json')
        selected = {sid for values in catalogue['task_routes'].values() for sid in values}
        self.assertEqual(selected, {s['id'] for s in catalogue['skills']})
        for case in fixture('tests/fixtures/agent-cases.json')['cases']:
            self.assertIn(case['route'], catalogue['task_routes'])

    def test_worked_examples_preserve_exact_dialogue_and_states(self):
        registry = fixture('tests/fixtures/capabilities-2026-11-13.json')
        for name in ['product-film', 'character-story', 'dialogue-shot']:
            data = fixture('examples/' + name + '/production-plan.json')
            result = flow_studio.validate(data, registry, date(2026, 11, 13))
            self.assertTrue(result['valid'], result)
            self.assertFalse(result['readiness']['generation_authorized'])
            if 'approved_copy' in data:
                self.assertIn(data['approved_copy'], result['shots'][0]['prompt'])
        self.assertEqual(fixture('examples/character-story/production-plan.json')['shots'][0]['state_out'],
                         fixture('examples/character-story/production-plan.json')['shots'][1]['state_in'])

    def test_synthesis_preview_leaves_curated_files_unchanged(self):
        paths = [*list((ROOT / 'wiki').rglob('*')), *list((ROOT / 'references/canon').rglob('*'))]
        before = {p: hashlib.sha256(p.read_bytes()).hexdigest() for p in paths if p.is_file()}
        result = synthesize_brain.preview(ROOT)
        after = {p: hashlib.sha256(p.read_bytes()).hexdigest() for p in before}
        self.assertEqual(before, after)
        self.assertFalse(result['writes_to_canonical'])

    def test_project_resume_and_versioned_packet_preserve_prior_output(self):
        with tempfile.TemporaryDirectory(prefix='flow-project-test-') as tmp:
            path = flow_project.create('a-film', 'Make a fictional short film.', tmp)
            self.assertFalse(flow_project.status(path)['approval_inferred'])
            with self.assertRaises(ValueError):
                flow_project.create('a-film', 'Do not overwrite.', tmp)
            target = path / 'production-packet.md'
            flow_project.write_versioned(target, 'accepted old packet')
            flow_project.write_versioned(target, 'changed packet')
            old = list((path / '.history/production-packet.md').iterdir())
            self.assertEqual(len(old), 1)
            self.assertEqual(old[0].read_text(), 'accepted old packet')

    def test_metadata_links_cannot_hide_a_visible_orphan(self):
        with tempfile.TemporaryDirectory(prefix='flow-graph-test-') as tmp:
            clone = Path(tmp) / 'pack'
            shutil.copytree(ROOT, clone, ignore=shutil.ignore_patterns('template-brain', 'sample-vault', '__pycache__', 'projects'))
            example = clone / 'wiki/concepts/Creative Direction.md'
            text = example.read_text().replace('"Creative Direction"', '"Orphaned Test"', 1)
            (clone / 'wiki/concepts/Orphaned Test.md').write_text(text)
            index = clone / 'wiki/index.md'
            index.write_text(index.read_text().replace('related:', 'hidden_related: "[[Orphaned Test]]"\nrelated:', 1))
            report = brain_health.health(clone)
            self.assertIn('wiki/concepts/Orphaned Test.md', report['orphans'])

    def test_dashboard_base_collision_is_detected(self):
        with tempfile.TemporaryDirectory(prefix='flow-ambiguity-test-') as tmp:
            clone = Path(tmp) / 'pack'
            shutil.copytree(ROOT, clone, ignore=shutil.ignore_patterns('template-brain', 'sample-vault', '__pycache__', 'projects'))
            (clone / 'wiki/meta/dashboard.base').write_text('views: []\n')
            index = clone / 'wiki/index.md'
            index.write_text(index.read_text() + '\n[[wiki/meta/dashboard]]\n')
            self.assertFalse(brain_health.health(clone)['passed'])


if __name__ == '__main__':
    unittest.main()
