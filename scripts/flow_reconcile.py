"""Record operator-observed result and billing evidence. Never grants generation authority."""
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import re


def contained(project, name, must_exist=True):
    if not isinstance(name, str) or not name:
        raise ValueError('A project-relative file path is required')
    path = project / name
    if not path.resolve().is_relative_to(project) or path.resolve() == project:
        raise ValueError('Reconciliation path escapes project')
    if must_exist and not path.is_file():
        raise ValueError('Required private evidence file is missing: ' + name)
    return path


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def key(row):
    values = [row.get(name) for name in ['approval', 'shot', 'take']]
    if not all(isinstance(value, str) and value.strip() for value in values):
        raise ValueError('Reconciliation requires approval, shot, and take identities')
    return hashlib.sha256('\n'.join(values).encode()).hexdigest()


def validate_record(project, row):
    if row.get('billing_known') is not True:
        raise ValueError('Unknown billing cannot be reconciled as zero')
    credits = row.get('actual_credits')
    if type(credits) not in {int, float} or not math.isfinite(credits) or credits < 0:
        raise ValueError('Actual credits must be a known nonnegative number')
    if row.get('outcome') not in {'completed', 'failed'}:
        raise ValueError('Record a completed or failed observed result')
    if not isinstance(row.get('recorded_by'), str) or not row['recorded_by'].strip():
        raise ValueError('The observing operator is required')
    if row['outcome'] == 'completed' and not re.fullmatch(r'[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}', row.get('native_media_id', '')):
        raise ValueError('Completed media requires its observed native identity')
    for field, path in [('evidence_sha256', contained(project, row.get('evidence_file'))),
                        ('dispatch_marker_sha256', contained(project, '.operator-locks/' + key(row) + '.json'))]:
        if not re.fullmatch(r'[a-f0-9]{64}', row.get(field, '')) or digest(path) != row[field]:
            raise ValueError('Reconciliation evidence or dispatch marker hash differs')
    marker = json.loads(contained(project, '.operator-locks/' + key(row) + '.json').read_text())
    if key(marker) != key(row):
        raise ValueError('Dispatch marker identity differs')


def reconcile(project, record_file):
    project = Path(project).resolve()
    record = json.loads(contained(project, record_file).read_text())
    if record.get('synthetic') or record.get('version') != 1:
        raise ValueError('Use an actual version 1 observation record, not a synthetic example')
    validate_record(project, record)
    lock_dir = contained(project, '.operator-locks', False)
    lock_dir.mkdir(exist_ok=True)
    reservation = contained(project, '.operator-locks/project.reservation', False)
    fd = os.open(reservation, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, 'O_NOFOLLOW', 0), 0o600)
    try:
        ledger = contained(project, 'submissions.jsonl', False)
        rows = [json.loads(line) for line in ledger.read_text().splitlines() if line.strip()] if ledger.exists() else []
        existing = [row for row in rows if row.get('event') == 'submission-reconciled' and key(row) == key(record)]
        if len(existing) > 1:
            raise ValueError('Duplicate reconciliation records require review')
        row = {name: record[name] for name in ['approval', 'shot', 'take', 'billing_known', 'actual_credits', 'outcome', 'recorded_by', 'evidence_file', 'evidence_sha256', 'dispatch_marker_sha256']}
        if 'native_media_id' in record:
            row['native_media_id'] = record['native_media_id']
        if existing and any(existing[0].get(name) != value for name, value in row.items()):
            raise ValueError('An existing reconciliation differs; preserve and review its evidence')
        event = {'version': 2, 'event': 'submission-reconciled', 'at': datetime.now(timezone.utc).isoformat(), 'evidence_class': 'operator-reported-result-and-billing', **row}
        if not existing:
            with ledger.open('a') as stream:
                stream.write(json.dumps(event) + '\n'); stream.flush(); os.fsync(stream.fileno())
            rows.append(event)
        resolved = set()
        for item in rows:
            if item.get('event') == 'submission-reconciled':
                validate_record(project, item)
                if key(item) in resolved:
                    raise ValueError('Duplicate reconciliation record')
                resolved.add(key(item))
        pending = {key(item) for item in rows if item.get('event') in {'submit-click-started', 'submit-click-returned', 'submission-uncertain'} and key(item) not in resolved}
        for path in lock_dir.glob('*.json'):
            marker = json.loads(path.read_text())
            if path.name != key(marker) + '.json':
                raise ValueError('Invalid dispatch marker filename')
            if key(marker) not in resolved:
                pending.add(key(marker))
        status_file = contained(project, 'project.json')
        status = json.loads(status_file.read_text())
        status['reconciliation_required'] = bool(pending)
        status_file.write_text(json.dumps(status, indent=2) + '\n')
        return {'passed': True, 'evidence_class': 'operator-reported-result-and-billing', 'already_recorded': bool(existing),
                'pending_dispatches': len(pending), 'reconciliation_required': bool(pending),
                'generation_authorized': status.get('generation_authorized') is True,
                'generation_authority_changed': False, 'runtime_gate_changed': False, 'provider_calls': 0}
    finally:
        own = os.fstat(fd)
        os.close(fd)
        if reservation.exists() and reservation.stat().st_ino == own.st_ino:
            reservation.unlink()
