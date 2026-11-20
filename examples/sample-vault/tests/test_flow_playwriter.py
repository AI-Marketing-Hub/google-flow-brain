"""Offline unit tests for scripts/flow_playwriter.py."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import flow_playwriter


class FlowPlaywriterTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='flow-pw-tests-')
        self.addCleanup(self.tmp.cleanup)
        self.project = Path(self.tmp.name) / 'demo-film'
        self.project.mkdir()

    def test_doctor_is_read_only_and_reports_structure(self):
        res = flow_playwriter.doctor(ROOT)
        self.assertEqual(res['evidence_class'], 'read-only-host-doctor')
        self.assertEqual(res['provider_calls'], 0)
        self.assertIn('binaries', res)
        self.assertIn('canonical_runtime_gate', res)
        self.assertFalse(res['canonical_runtime_gate']['live_input_enabled'])
        self.assertFalse(res['canonical_runtime_gate']['live_dispatch_enabled'])

    def test_create_override_defaults_to_blocked_and_stays_in_project(self):
        url = 'https://flow.google.com/project/00000000-0000-4000-8000-000000000000'
        res = flow_playwriter.create_override(self.project, url, 'Daniel', 'Controlled local test')
        self.assertTrue(res['passed'])
        self.assertFalse(res['canonical_runtime_changed'])
        data = json.loads((self.project / 'runtime-override.json').read_text())
        self.assertEqual(data['version'], 1)
        self.assertFalse(data['live_input_enabled'])
        self.assertFalse(data['live_dispatch_enabled'])
        with self.assertRaises(ValueError):
            flow_playwriter.create_override(self.project, url, 'Daniel', 'Escape test', out_rel='../outside.json')
        with self.assertRaises(ValueError):
            flow_playwriter.create_override(self.project, 'https://example.com/bad', 'Daniel', 'Bad URL')

    def test_prep_reconcile_hashes_evidence_and_applies_cleanly(self):
        approval_id = 'run-123'
        shot_id = 'S01'
        take = 'T01'
        take_hash = hashlib.sha256(f'{approval_id}\n{shot_id}\n{take}'.encode()).hexdigest()
        lock_dir = self.project / '.operator-locks'
        lock_dir.mkdir()
        (lock_dir / f'{take_hash}.json').write_text(json.dumps({
            'approval': approval_id, 'shot': shot_id, 'take': take, 'quote_credits': 24,
        }))
        (self.project / 'project.json').write_text(json.dumps({
            'generation_authorized': False, 'approval_consumed': True, 'reconciliation_required': True,
        }))
        (self.project / 'submissions.jsonl').write_text(json.dumps({
            'version': 2, 'event': 'submit-click-started', 'approval': approval_id, 'shot': shot_id, 'take': take, 'quote_credits': 24,
        }) + '\n')
        (self.project / 'evidence.txt').write_text('observed 24 credit delta')
        media_uuid = '11111111-1111-4111-8111-111111111111'
        res = flow_playwriter.prep_reconcile(
            self.project, approval_id, shot_id, take, 'evidence.txt', 24, 'completed', 'Daniel',
            native_media_id=media_uuid, apply_now=True,
        )
        self.assertTrue(res['passed'])
        self.assertTrue(res['applied'])
        self.assertFalse(res['reconciliation']['reconciliation_required'])
        status = json.loads((self.project / 'project.json').read_text())
        self.assertFalse(status['reconciliation_required'])

    def test_prep_review_decodes_mp4_extracts_frames_and_keeps_human_flags_false(self):
        ffmpeg = shutil.which('ffmpeg')
        ffprobe = shutil.which('ffprobe')
        if not ffmpeg or not ffprobe:
            self.skipTest('ffmpeg/ffprobe unavailable')
        renders = self.project / 'renders'
        renders.mkdir()
        video = renders / 'S01-T01.mp4'
        subprocess.run([
            ffmpeg, '-y', '-v', 'error',
            '-f', 'lavfi', '-i', 'color=c=blue:s=320x180:d=1:r=24',
            '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo',
            '-t', '1', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-c:a', 'aac',
            str(video),
        ], check=True, capture_output=True, text=True)
        res = flow_playwriter.prep_review(self.project, 'renders/S01-T01.mp4', 'S01', 'T01', fps=2.0)
        self.assertTrue(res['passed'])
        self.assertTrue(res['probe']['complete_decode_passed'])
        self.assertGreaterEqual(res['frames_extracted'], 2)
        self.assertIsNotNone(res['contact_sheet'])
        self.assertTrue((self.project / res['contact_sheet']).is_file())
        record = json.loads((self.project / res['review_record']).read_text())
        self.assertFalse(record['full_speed_playback_reviewed'])
        self.assertFalse(record['audio_listened'])
        self.assertFalse(record['human_accepted'])

    def test_parse_marker_json(self):
        parsed = flow_playwriter.parse_marker_json('noise\n__FLOW_JSON__{"ok":true}\n')
        self.assertEqual(parsed, {'ok': True})
        prefixed = flow_playwriter.parse_marker_json('Console output:\n[log] __FLOW_JSON__{"ok":2}\n')
        self.assertEqual(prefixed, {'ok': 2})
        with self.assertRaises(ValueError):
            flow_playwriter.parse_marker_json('no marker here')

    def test_parse_session_id_handles_playwriter_012_banner(self):
        sample = (
            'CDP relay server started successfully\n'
            'Extension connected\n'
            'Session 8 created. Use with: playwriter -s 8 -e "..."\n'
            'Tip: Need stealth browsing...\n'
        )
        self.assertEqual(flow_playwriter.parse_session_id(sample), '8')
        self.assertEqual(flow_playwriter.parse_session_id('42\n'), '42')
        with self.assertRaises(ValueError):
            flow_playwriter.parse_session_id('unexpected error text')


if __name__ == '__main__':
    unittest.main()
