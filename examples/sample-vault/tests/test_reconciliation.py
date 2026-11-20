"""Operator-reported billing records never grant generation authority."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import flow_reconcile


class ReconciliationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='flow-reconcile-')
        self.addCleanup(self.tmp.cleanup)
        self.project = Path(self.tmp.name) / 'project'; self.project.mkdir()
        (self.project / '.operator-locks').mkdir()
        self.status = {'generation_authorized': False, 'approval_consumed': True, 'reconciliation_required': True}
        self.save('project.json', self.status)
        marker = {'approval': 'actual-receipt', 'shot': 'S01', 'take': 'T01'}
        self.marker_file = '.operator-locks/' + flow_reconcile.key(marker) + '.json'
        self.save(self.marker_file, marker)
        self.save('observation.txt', 'Operator observed the result and the account charge.')
        self.record = {'version': 1, **marker, 'billing_known': True, 'actual_credits': 24, 'outcome': 'completed',
                       'native_media_id': '11111111-1111-4111-8111-111111111111', 'recorded_by': 'Test operator',
                       'evidence_file': 'observation.txt', 'evidence_sha256': self.hash('observation.txt'),
                       'dispatch_marker_sha256': self.hash(self.marker_file)}
        self.save('record.json', self.record)
        self.save('submissions.jsonl', json.dumps({'event': 'submit-click-started', **marker, 'quote_credits': 24}) + '\n')

    def save(self, name, data):
        (self.project / name).write_text(data if isinstance(data, str) else json.dumps(data))

    def hash(self, name):
        return hashlib.sha256((self.project / name).read_bytes()).hexdigest()

    def run_record(self):
        return flow_reconcile.reconcile(self.project, 'record.json')

    def test_reconciliation_preserves_all_generation_authority(self):
        result = self.run_record()
        self.assertTrue(result['passed'])
        self.assertFalse(result['reconciliation_required'])
        self.assertFalse(result['generation_authority_changed'])
        status = json.loads((self.project / 'project.json').read_text())
        self.assertFalse(status['generation_authorized'])
        self.assertTrue(status['approval_consumed'])
        self.assertEqual(result['evidence_class'], 'operator-reported-result-and-billing')

    def test_unknown_billing_and_boolean_credit_values_fail(self):
        before = (self.project / 'submissions.jsonl').read_bytes()
        for values in [{'billing_known': False, 'actual_credits': 0}, {'billing_known': True, 'actual_credits': False}, {'billing_known': True, 'actual_credits': None}]:
            self.save('record.json', {**self.record, **values})
            with self.assertRaises(ValueError): self.run_record()
            self.assertEqual((self.project / 'submissions.jsonl').read_bytes(), before)

    def test_changed_evidence_and_marker_fail(self):
        self.save('observation.txt', 'Changed evidence')
        with self.assertRaises(ValueError): self.run_record()
        self.record['evidence_sha256'] = self.hash('observation.txt'); self.save('record.json', self.record)
        self.save(self.marker_file, {'approval': 'different', 'shot': 'S01', 'take': 'T01'})
        with self.assertRaises(ValueError): self.run_record()

    def test_other_pending_marker_keeps_project_blocked(self):
        marker = {'approval': 'other-receipt', 'shot': 'S02', 'take': 'T01'}
        self.save('.operator-locks/' + flow_reconcile.key(marker) + '.json', marker)
        result = self.run_record()
        self.assertEqual(result['pending_dispatches'], 1)
        self.assertTrue(result['reconciliation_required'])

    def test_replay_is_idempotent_and_does_not_duplicate_events(self):
        self.run_record(); before = (self.project / 'submissions.jsonl').read_bytes()
        result = self.run_record()
        self.assertTrue(result['already_recorded'])
        self.assertEqual((self.project / 'submissions.jsonl').read_bytes(), before)

    def test_existing_project_reservation_is_preserved(self):
        self.save('.operator-locks/project.reservation', 'Existing operation or stale reservation')
        before = (self.project / 'submissions.jsonl').read_bytes()
        with self.assertRaises(FileExistsError): self.run_record()
        self.assertEqual((self.project / 'submissions.jsonl').read_bytes(), before)
        self.assertTrue((self.project / '.operator-locks/project.reservation').exists())

    def test_escaped_evidence_is_rejected(self):
        outside = Path(self.tmp.name) / 'outside.txt'; outside.write_text('Outside evidence')
        (self.project / 'observation.txt').unlink(); (self.project / 'observation.txt').symlink_to(outside)
        with self.assertRaisesRegex(ValueError, 'escapes project'): self.run_record()

    def test_malformed_native_id_is_not_a_completed_result(self):
        self.record['native_media_id']='-'*36
        self.save('record.json',self.record)
        with self.assertRaisesRegex(ValueError,'native identity'):self.run_record()

    def test_incomplete_returned_history_remains_pending(self):
        with (self.project / 'submissions.jsonl').open('a') as stream:
            stream.write(json.dumps({'event':'submit-click-returned','approval':'older','shot':'S00','take':'T01','outcome':'not-yet-reconciled'})+'\n')
        result=self.run_record()
        self.assertTrue(result['reconciliation_required'])
        self.assertEqual(result['pending_dispatches'],1)

    def test_actual_operator_cli_records_only_local_facts(self):
        result = subprocess.run([sys.executable, '-B', str(ROOT / 'scripts/flow_operator.py'), 'reconcile', str(self.project), '--record', 'record.json'], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        data = json.loads(result.stdout)
        self.assertFalse(data['generation_authority_changed'])
        self.assertFalse(data['runtime_gate_changed'])
        self.assertEqual(data['provider_calls'], 0)


if __name__ == '__main__': unittest.main()
