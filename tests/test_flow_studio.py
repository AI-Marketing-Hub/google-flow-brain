"""Behavioral tests for costly preflight failure modes and evidence boundaries."""
import copy
from datetime import date
import importlib.util
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


def module(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / 'scripts' / f'{name}.py')
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


studio, reviewer = module('flow_studio'), module('review_clip')


class ProductionTests(unittest.TestCase):
    def setUp(self):
        self.plan = json.loads((ROOT / 'examples/production-plan.json').read_text())
        self.registry = json.loads((ROOT / 'tests/fixtures/capabilities-2026-11-13.json').read_text())

    def run_plan(self):
        return studio.validate(self.plan, self.registry, date(2026, 11, 13))

    def invalid(self, text):
        report = self.run_plan()
        self.assertFalse(report['valid'], report)
        self.assertIn(text, report['errors'][0])

    def test_documentation_estimate_and_timeline(self):
        r = self.run_plan()
        self.assertTrue(r['valid'], r)
        self.assertEqual((r['total_estimated_credits'], r['runtime']), (72, 24))
        self.assertFalse(r['execution_enabled'])
        self.assertFalse(r['live_account_verified'])
        self.assertTrue(r['approval_required'])

    def test_unknown_plan_does_not_mean_zero(self):
        self.plan['profile']['plan'] = 'unknown'
        self.assertIsNone(self.run_plan()['total_estimated_credits'])

    def test_output_count_multiplies_cost(self):
        self.plan['shots'][0]['outputs'] = 2
        self.plan['credit_budget'] = 100
        self.assertEqual(self.run_plan()['total_estimated_credits'], 96)

    def test_subscriber_long_clip_tier(self):
        self.plan['shots'] = [self.plan['shots'][0]]
        self.plan['shots'][0].update(duration=15, edit_duration=15)
        self.plan['target_runtime'] = 15
        self.assertEqual(self.run_plan()['total_estimated_credits'], 60)

    def test_free_long_clip_rejected(self):
        self.plan['profile']['plan'] = 'free'
        self.plan['shots'][0]['duration'] = 15
        self.invalid('not supported')

    def test_expired_registry(self):
        self.registry['refresh_due'] = '2026-11-12'
        self.invalid('verification window')

    def test_future_registry(self):
        self.registry['verified'] = '2026-11-14'
        self.invalid('verification window')

    def test_legacy_models_rejected_for_new_work(self):
        for model in ['veo-3.1-fast', 'veo-3.1-quality', 'omni-flash-1.1', 'invented-model']:
            with self.subTest(model=model):
                self.plan['profile']['model'] = model
                self.invalid('retiring model')

    def test_api_is_not_flow(self):
        self.plan['surface'] = 'gemini-api'
        self.invalid('flow-web only')

    def test_noninteger_duration(self):
        for value in [8.5, True, '8', -1, None]:
            with self.subTest(value=value):
                self.plan['shots'][0]['duration'] = value
                self.invalid('integer')

    def test_missing_reference(self):
        self.plan['shots'][0]['references'] = ['missing']
        self.invalid('unresolved references')

    def test_first_last_needs_two_assets(self):
        self.plan['shots'][0].update(mode='first-last', references=['seed'])
        self.invalid('at least 2')

    def test_reference_duplicate(self):
        self.plan['shots'][0]['references'] = ['seed', 'seed']
        self.invalid('duplicate references')

    def test_cycle_and_forward_dependency(self):
        self.plan['shots'][0]['depends_on'] = ['S03']
        self.invalid('cyclic')

    def test_duplicate_shots(self):
        self.plan['shots'][1]['id'] = 'S01'
        self.invalid('duplicate shot')

    def test_state_change_requires_reset_or_story_event(self):
        self.plan['shots'][1]['state_in']['seed'] = 'broken'
        self.invalid('continuity mismatch')

    def test_explained_reset(self):
        self.plan['shots'][1].update(transition='reset', reset_reason='An authored time jump')
        self.plan['shots'][1]['state_in']['seed'] = 'broken'
        self.assertTrue(self.run_plan()['valid'])

    def test_backward_reference(self):
        self.plan['shots'][0]['prompt'] = 'As before, the seed glows.'
        self.invalid('backward reference')

    def test_prohibited_dash(self):
        self.plan['shots'][0]['prompt'] = 'seed' + chr(0x2014) + 'glows'
        self.invalid('dash character')

    def test_budget_failure(self):
        self.plan['credit_budget'] = 71
        self.invalid('exceed budget')

    def test_nan_budget(self):
        self.plan['credit_budget'] = float('nan')
        self.invalid('finite number')

    def test_edit_duration_cannot_exceed_generation(self):
        self.plan['shots'][0]['edit_duration'] = 9
        self.invalid('exceeds the generated duration')

    def test_overlap_arithmetic(self):
        self.plan['shots'][1]['overlap'] = 1
        self.plan['target_runtime'] = 23
        self.assertEqual(self.run_plan()['runtime'], 23)

    def test_first_shot_cannot_overlap(self):
        self.plan['shots'][0]['overlap'] = 1
        self.invalid('invalid edit overlap')

    def test_runtime_mismatch(self):
        self.plan['target_runtime'] = 25
        self.invalid('does not match target')

    def test_lite_reference_duration(self):
        self.plan['profile']['model'] = 'veo-3.1-lite'
        self.plan['shots'][0]['duration'] = 6
        self.invalid('not supported')

    def test_lite_no_extend(self):
        self.plan['profile']['model'] = 'veo-3.1-lite'
        self.plan['shots'][0]['mode'] = 'extend'
        self.invalid('not supported')

    def test_lite_720p(self):
        self.plan['profile'].update(model='veo-3.1-lite', resolution='360p')
        self.invalid('requires 720p')

    def test_lite_cost_and_ultra(self):
        self.plan['profile']['model'] = 'veo-3.1-lite'
        self.assertEqual(self.run_plan()['total_estimated_credits'], 30)
        self.plan['profile']['plan'] = 'ultra'
        self.assertEqual(self.run_plan()['total_estimated_credits'], 15)

    def test_missing_audio(self):
        self.plan['shots'][0]['audio'] = ''
        self.invalid('audio must be nonempty')

    def test_hash_changes_on_paid_plan_change(self):
        old = self.run_plan()['plan_sha256']
        self.plan['shots'][0]['outputs'] = 2
        self.plan['credit_budget'] = 100
        self.assertNotEqual(old, self.run_plan()['plan_sha256'])

    def test_deterministic_render(self):
        a, b = self.run_plan(), self.run_plan()
        self.assertEqual(studio.render(a), studio.render(b))


class ReviewTests(unittest.TestCase):
    def test_empty_is_no_data(self):
        result = reviewer.review({'ratings': {}, 'observed': []})
        self.assertIsNone(result['score'])
        self.assertEqual(result['verdict'], 'review-incomplete')

    def test_frames_do_not_prove_motion_or_audio(self):
        result = reviewer.review({'ratings': {x: 5 for x in reviewer.WEIGHTS}, 'observed': ['frames']})
        self.assertIsNone(result['score'])
        self.assertIn('motion', result['missing_evidence_or_ratings'])

    def test_blocker_overrides_score(self):
        result = reviewer.review({'ratings': {x: 5 for x in reviewer.WEIGHTS},
                                  'observed': ['frames', 'video', 'audio'], 'blockers': ['wrong product'],
                                  'media': {'clip_id': 'C01', 'take': 'T01', 'file': 'candidate.mp4',
                                            'sha256': 'a' * 64, 'reviewer': 'Test operator', 'observed_range': [0,8]}})
        self.assertEqual(result['score'], 100)
        self.assertEqual(result['verdict'], 'revise-candidate')

    def test_bad_rating_rejected(self):
        with self.assertRaises(ValueError):
            reviewer.review({'ratings': {'story': 6}})


if __name__ == '__main__':
    unittest.main()
