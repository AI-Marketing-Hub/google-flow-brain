#!/usr/bin/env python3
"""Playwriter session orchestrator and media helper for Google Flow Studio.

Wraps the local Playwriter CLI and scripts/flow_browser_actions.js with strict
dry-run defaults, path containment, ffprobe decode checks, reconciliation prep,
and ffmpeg review-frame extraction. Never bypasses runtime gates or approvals.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import socket
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
BROWSER_ACTIONS = ROOT / 'scripts' / 'flow_browser_actions.js'
HOST_CONTRACT = ROOT / 'references' / 'operator' / 'host-contract.json'
RUNTIME_STATUS = ROOT / 'references' / 'operator' / 'runtime-status.json'
PLAYWRITER_EXT_ID = 'jfeammnjpkecdekppnclgkkffahnhfhe'
FLOW_PROJECT_URL_RE = re.compile(r'^https://flow\.google\.com/project/[a-f0-9-]+/?$')
UUID_RE = re.compile(r'^[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}$')
SHA256_RE = re.compile(r'^[a-f0-9]{64}$')


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def contained_path(project: Path, relative: str, must_exist: bool = False) -> Path:
    if not isinstance(relative, str) or not relative.strip():
        raise ValueError('A project-relative path is required')
    project_resolved = project.resolve()
    target = (project_resolved / relative).resolve()
    if target == project_resolved or not target.is_relative_to(project_resolved):
        raise ValueError(f'Path escapes project boundary: {relative}')
    if must_exist and not target.is_file():
        raise ValueError(f'Expected project file does not exist: {relative}')
    return target


def validate_project_url(url: str, allow_localhost: bool = False) -> str:
    cleaned = url.rstrip('/')
    if FLOW_PROJECT_URL_RE.fullmatch(cleaned):
        return cleaned
    if allow_localhost and re.fullmatch(r'^http://127\.0\.0\.1:\d+(/.*)?$', cleaned):
        return cleaned
    raise ValueError('Project URL must match https://flow.google.com/project/<uuid>')


def playwriter_bin() -> str:
    found = shutil.which('playwriter')
    if not found:
        raise FileNotFoundError('playwriter CLI not found on PATH; install with: npm install -g playwriter')
    return found


def check_tcp(host: str, port: int, timeout: float = 0.5) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


def cmd_version(binary: str | None) -> str | None:
    if not binary:
        return None
    try:
        proc = subprocess.run([binary, '--version'], capture_output=True, text=True, timeout=5)
        text = (proc.stdout or proc.stderr).strip()
        return text.splitlines()[0] if text else None
    except (OSError, subprocess.SubprocessError):
        return None


def find_extension_installs() -> list[dict]:
    home = Path.home()
    candidates = [
        ('flatpak-brave', home / '.var/app/com.brave.Browser/config/BraveSoftware/Brave-Browser'),
        ('native-brave', home / '.config/BraveSoftware/Brave-Browser'),
        ('native-chrome', home / '.config/google-chrome'),
        ('flatpak-chrome', home / '.var/app/com.google.Chrome/config/google-chrome'),
    ]
    found = []
    for label, base in candidates:
        if not base.is_dir():
            continue
        for ext_dir in sorted(base.glob(f'*/Extensions/{PLAYWRITER_EXT_ID}/*')):
            if (ext_dir / 'manifest.json').is_file():
                found.append({'browser': label, 'profile': ext_dir.parents[2].name, 'version': ext_dir.name, 'path': str(ext_dir)})
    return found


def doctor(root: Path = ROOT) -> dict:
    pw = shutil.which('playwriter')
    node = shutil.which('node')
    ffmpeg = shutil.which('ffmpeg')
    ffprobe = shutil.which('ffprobe')
    gfb = shutil.which('google-flow-brain')
    contract = json.loads((root / 'references/operator/host-contract.json').read_text()) if (root / 'references/operator/host-contract.json').is_file() else {}
    runtime = json.loads((root / 'references/operator/runtime-status.json').read_text()) if (root / 'references/operator/runtime-status.json').is_file() else {}
    relay_up = check_tcp('127.0.0.1', 19988)
    extensions = find_extension_installs()
    home = Path.home()
    skills = {
        'antigravity_playwriter': (home / '.gemini/config/skills/playwriter/SKILL.md').is_file(),
        'agents_playwriter': (home / '.agents/skills/playwriter/SKILL.md').is_file(),
        'antigravity_flow_brain': (home / '.gemini/config/skills/google-flow-brain/SKILL.md').is_file(),
    }
    issues = []
    if not pw:
        issues.append('playwriter CLI missing from PATH')
    if not node:
        issues.append('node missing from PATH')
    if not ffmpeg or not ffprobe:
        issues.append('ffmpeg/ffprobe missing from PATH')
    if not extensions:
        issues.append('Playwriter browser extension not detected in Brave or Chrome profiles')
    if not (root / 'scripts/flow_browser_actions.js').is_file():
        issues.append('scripts/flow_browser_actions.js missing')
    return {
        'passed': not issues,
        'evidence_class': 'read-only-host-doctor',
        'root': str(root),
        'binaries': {
            'playwriter': {'path': pw, 'version': cmd_version(pw), 'contract_version': contract.get('playwriter_package_version')},
            'node': {'path': node, 'version': cmd_version(node)},
            'ffmpeg': {'path': ffmpeg},
            'ffprobe': {'path': ffprobe},
            'google_flow_brain': {'path': gfb},
        },
        'relay_localhost_19988_listening': relay_up,
        'browser_extensions': extensions,
        'skills': skills,
        'canonical_runtime_gate': {
            'live_input_enabled': runtime.get('live_input_enabled'),
            'live_dispatch_enabled': runtime.get('live_dispatch_enabled'),
            'verified': runtime.get('verified'),
        },
        'issues': issues,
        'provider_calls': 0,
    }


def run_playwriter(args: list[str], timeout: int = 60) -> subprocess.CompletedProcess:
    cmd = [playwriter_bin(), *args]
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    if proc.returncode != 0:
        raise RuntimeError(f'playwriter failed ({proc.returncode}): {(proc.stderr or proc.stdout).strip()}')
    return proc


def build_context_expr(project: Path, runtime_override: str | None = None) -> str:
    override_part = f', runtimeOverrideFile: {json.dumps(runtime_override)}' if runtime_override else ''
    return (
        'state.flowOps.forPage({'
        'page: state.page, snapshot, getLatestLogs, emit: () => {}, fetch, signal, '
        f'projectDir: {json.dumps(str(project.resolve()))}, '
        'projectUrl: state.flowProjectUrl'
        f'{override_part}'
        '})'
    )


def parse_session_id(stdout: str) -> str:
    match = re.search(r'\bSession\s+([A-Za-z0-9_-]+)\s+created\b', stdout)
    if match:
        return match.group(1)
    for line in reversed(stdout.splitlines()):
        token = line.strip()
        if re.fullmatch(r'[A-Za-z0-9_-]+', token):
            return token
    raise ValueError(f'Could not parse session ID from playwriter output: {stdout.strip()[:300]}')


def parse_marker_json(stdout: str, marker: str = '__FLOW_JSON__') -> dict:
    for line in reversed(stdout.splitlines()):
        idx = line.find(marker)
        if idx >= 0:
            return json.loads(line[idx + len(marker):])
    raise ValueError(f'Missing structured output from Playwriter: {stdout.strip()[:400]}')


def bootstrap_session(
    project: Path,
    project_url: str,
    session: str | None = None,
    tab_group: str = 'flow',
    patchright: bool = True,
    runtime_override: str | None = None,
    allow_localhost: bool = False,
    root: Path = ROOT,
) -> dict:
    project_resolved = project.resolve()
    if not project_resolved.is_dir():
        raise ValueError(f'Project folder does not exist: {project}')
    cleaned_url = validate_project_url(project_url, allow_localhost=allow_localhost)
    if runtime_override:
        contained_path(project_resolved, runtime_override, must_exist=True)
    if not session:
        new_args = ['session', 'new', '--tab-group', tab_group]
        if patchright and not allow_localhost:
            new_args.append('--patchright')
        proc = run_playwriter(new_args, timeout=30)
        session = parse_session_id(proc.stdout)
    bind_js = (
        f'state.flowBrainRoot = {json.dumps(str(root.resolve()))}; '
        f'state.flowProjectDir = {json.dumps(str(project_resolved))}; '
        f'state.flowProjectUrl = {json.dumps(cleaned_url)}; '
        f'state.flowRuntimeOverride = {json.dumps(runtime_override)}; '
        'const pages = context.pages(); '
        'const target = pages.find(p => p.url().split("?")[0].replace(/\\/$/, "") === state.flowProjectUrl || p.url().split("?")[0].startsWith(state.flowProjectUrl + "/edit/")); '
        'if (target) state.page = target; '
        'console.log("__FLOW_JSON__" + JSON.stringify({session_bound: true, matched_tab: Boolean(target), matched_url: target ? target.url() : null, open_tabs: pages.length}));'
    )
    bind_res = parse_marker_json(run_playwriter(['-s', session, '-e', bind_js], timeout=30).stdout)
    run_playwriter(['-s', session, '-f', str((root / 'scripts/flow_browser_actions.js').resolve())], timeout=30)
    verify_js = 'console.log("__FLOW_JSON__" + JSON.stringify({loaded: Boolean(state.flowOps), version: state.flowOps?.version ?? null, capabilities: state.flowOps?.capabilities ?? []}));'
    verify_res = parse_marker_json(run_playwriter(['-s', session, '-e', verify_js], timeout=30).stdout)
    return {
        'passed': bool(verify_res.get('loaded')),
        'session': session,
        'project': str(project_resolved),
        'project_url': cleaned_url,
        'runtime_override': runtime_override,
        'tab': bind_res,
        'library': verify_res,
        'provider_calls': 0,
    }


def inspect_session(session: str, project: Path, runtime_override: str | None = None, save: bool = False) -> dict:
    project_resolved = project.resolve()
    ctx_expr = build_context_expr(project_resolved, runtime_override)
    js = (
        'if (!state.page) throw new Error("No matched Flow tab in session; open the exact project URL in Brave and re-run bootstrap"); '
        f'const op = {ctx_expr}; '
        'const result = await op.inspectProject(); '
        'console.log("__FLOW_JSON__" + JSON.stringify(result));'
    )
    data = parse_marker_json(run_playwriter(['-s', session, '-e', js], timeout=45).stdout)
    saved_to = None
    if save:
        obs_dir = project_resolved / 'observations'
        obs_dir.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
        dest = obs_dir / f'{stamp}-inspect.json'
        dest.write_text(json.dumps(data, indent=2) + '\n')
        saved_to = str(dest.relative_to(project_resolved))
    return {'passed': True, 'session': session, 'saved_to': saved_to, 'inspection': data}


def stage_shot(
    session: str,
    project: Path,
    approval_file: str,
    shot_id: str,
    option_name: str | None = None,
    execute: bool = False,
    runtime_override: str | None = None,
) -> dict:
    project_resolved = project.resolve()
    approval_path = contained_path(project_resolved, approval_file, must_exist=True)
    approval = json.loads(approval_path.read_text())
    shots = [s for s in approval.get('shots', []) if s.get('id') == shot_id]
    if len(shots) != 1:
        raise ValueError(f'Shot {shot_id} is absent or ambiguous in {approval_file}')
    shot = shots[0]
    ctx_expr = build_context_expr(project_resolved, runtime_override)
    payload = {
        'prompt': {'file': shot['prompt_file'], 'sha256': shot['prompt_sha256'], 'execute': bool(execute)},
        'profile': shot['profile'],
        'execute': bool(execute),
        'attach': {'optionName': option_name, 'reference': shot['references'][0], 'execute': bool(execute)} if option_name and shot.get('references') else None,
    }
    js = (
        'if (!state.page) throw new Error("No matched Flow tab in session; run bootstrap first"); '
        f'const op = {ctx_expr}; '
        f'const cfg = {json.dumps(payload)}; '
        'const out = {}; '
        'out.prompt = await op.fillPrompt(cfg.prompt); '
        'if (cfg.attach) out.attach = await op.attachImage(cfg.attach); '
        'out.profile = await op.setProfile(cfg.profile, { execute: cfg.execute }); '
        'console.log("__FLOW_JSON__" + JSON.stringify(out));'
    )
    result = parse_marker_json(run_playwriter(['-s', session, '-e', js], timeout=60).stdout)
    return {'passed': True, 'session': session, 'shot': shot_id, 'execute_requested': bool(execute), 'result': result}


def prepare_or_submit(
    session: str,
    project: Path,
    approval_file: str,
    shot_id: str,
    submit: bool = False,
    execute: bool = False,
    runtime_override: str | None = None,
) -> dict:
    project_resolved = project.resolve()
    contained_path(project_resolved, approval_file, must_exist=True)
    ctx_expr = build_context_expr(project_resolved, runtime_override)
    if submit:
        call = f'await op.submitOnce({json.dumps({"approvalFile": approval_file, "shotId": shot_id, "execute": bool(execute)})})'
    else:
        call = f'await op.prepareSubmission({json.dumps({"approvalFile": approval_file, "shotId": shot_id})})'
    js = (
        'if (!state.page) throw new Error("No matched Flow tab in session; run bootstrap first"); '
        f'const op = {ctx_expr}; '
        f'const res = {call}; '
        'console.log("__FLOW_JSON__" + JSON.stringify(res));'
    )
    result = parse_marker_json(run_playwriter(['-s', session, '-e', js], timeout=60).stdout)
    return {'passed': True, 'session': session, 'mode': 'submit' if submit else 'prepare', 'execute_requested': bool(execute), 'result': result}


def wait_for_result(
    session: str,
    project: Path,
    baseline_titles: list[str],
    timeout_sec: int = 180,
    poll_sec: int = 5,
    runtime_override: str | None = None,
) -> dict:
    project_resolved = project.resolve()
    ctx_expr = build_context_expr(project_resolved, runtime_override)
    args_obj = {'previousTitles': baseline_titles, 'timeoutMs': max(1, timeout_sec) * 1000, 'pollMs': max(1, poll_sec) * 1000}
    js = (
        'if (!state.page) throw new Error("No matched Flow tab in session; run bootstrap first"); '
        f'const op = {ctx_expr}; '
        f'const res = await op.waitForNewResult({json.dumps(args_obj)}); '
        'console.log("__FLOW_JSON__" + JSON.stringify(res));'
    )
    result = parse_marker_json(run_playwriter(['-s', session, '-e', js], timeout=max(30, timeout_sec + 30)).stdout)
    return {'passed': bool(result.get('found')), 'session': session, 'result': result}


def probe_media(video_path: Path) -> dict:
    ffprobe = shutil.which('ffprobe')
    if not ffprobe:
        return {'probed': False, 'reason': 'ffprobe not found'}
    proc = subprocess.run(
        [ffprobe, '-v', 'error', '-show_format', '-show_streams', '-of', 'json', str(video_path)],
        capture_output=True, text=True, timeout=30,
    )
    if proc.returncode != 0:
        raise RuntimeError(f'ffprobe failed: {proc.stderr.strip()}')
    raw = json.loads(proc.stdout)
    streams = raw.get('streams', [])
    v_stream = next((s for s in streams if s.get('codec_type') == 'video'), None)
    a_stream = next((s for s in streams if s.get('codec_type') == 'audio'), None)
    decode_ok = None
    ffmpeg = shutil.which('ffmpeg')
    if ffmpeg:
        dec = subprocess.run([ffmpeg, '-v', 'error', '-i', str(video_path), '-f', 'null', '-'], capture_output=True, text=True, timeout=60)
        decode_ok = dec.returncode == 0 and not dec.stderr.strip()
    return {
        'probed': True,
        'complete_decode_passed': decode_ok,
        'duration_seconds': float(raw.get('format', {}).get('duration', 0) or 0),
        'size_bytes': int(raw.get('format', {}).get('size', video_path.stat().st_size)),
        'video': None if not v_stream else {
            'codec': v_stream.get('codec_name'),
            'width': v_stream.get('width'),
            'height': v_stream.get('height'),
            'fps': v_stream.get('r_frame_rate'),
            'nb_frames': v_stream.get('nb_frames'),
        },
        'audio': None if not a_stream else {
            'codec': a_stream.get('codec_name'),
            'sample_rate': a_stream.get('sample_rate'),
            'channels': a_stream.get('channels'),
        },
    }


def download_original(
    session: str,
    project: Path,
    editor_asset_id: str,
    destination: str,
    expected_sha256: str | None = None,
    expected_media_id: str | None = None,
    mode: str = 'auto',
    runtime_override: str | None = None,
) -> dict:
    project_resolved = project.resolve()
    dest_path = contained_path(project_resolved, destination, must_exist=False)
    ctx_expr = build_context_expr(project_resolved, runtime_override)
    req = {
        'editorAssetId': editor_asset_id,
        'destination': destination,
        'mode': mode,
    }
    if expected_sha256:
        req['expectedSha256'] = expected_sha256
    if expected_media_id:
        req['expectedMediaId'] = expected_media_id
    js = (
        'if (!state.page) throw new Error("No matched Flow tab in session; run bootstrap first"); '
        f'const op = {ctx_expr}; '
        f'const res = await op.downloadOriginal({json.dumps(req)}); '
        'console.log("__FLOW_JSON__" + JSON.stringify(res));'
    )
    result = parse_marker_json(run_playwriter(['-s', session, '-e', js], timeout=90).stdout)
    probe = probe_media(dest_path) if dest_path.is_file() else {'probed': False}
    meta_path = dest_path.with_suffix(dest_path.suffix + '.meta.json')
    meta_payload = {
        'version': 1,
        'downloaded_at': datetime.now(timezone.utc).isoformat(),
        'download': result,
        'probe': probe,
        'review_status': {
            'complete_technical_decode': probe.get('complete_decode_passed') is True,
            'full_speed_playback_reviewed': False,
            'audio_listened': False,
            'human_accepted': False,
        },
    }
    meta_path.write_text(json.dumps(meta_payload, indent=2) + '\n')
    return {
        'passed': True,
        'session': session,
        'download': result,
        'probe': probe,
        'meta_file': str(meta_path.relative_to(project_resolved)),
    }


def prep_reconcile(
    project: Path,
    approval_id: str,
    shot_id: str,
    take: str,
    evidence_rel: str,
    actual_credits: float,
    outcome: str,
    recorded_by: str,
    native_media_id: str | None = None,
    out_rel: str | None = None,
    apply_now: bool = False,
) -> dict:
    project_resolved = project.resolve()
    evidence_path = contained_path(project_resolved, evidence_rel, must_exist=True)
    take_hash = hashlib.sha256(f'{approval_id}\n{shot_id}\n{take}'.encode()).hexdigest()
    marker_rel = f'.operator-locks/{take_hash}.json'
    marker_path = contained_path(project_resolved, marker_rel, must_exist=True)
    record = {
        'version': 1,
        'approval': approval_id,
        'shot': shot_id,
        'take': take,
        'billing_known': True,
        'actual_credits': actual_credits,
        'outcome': outcome,
        'recorded_by': recorded_by,
        'evidence_file': evidence_rel,
        'evidence_sha256': sha256_file(evidence_path),
        'dispatch_marker_sha256': sha256_file(marker_path),
    }
    if outcome == 'completed':
        if not native_media_id or not UUID_RE.fullmatch(native_media_id):
            raise ValueError('Completed reconciliation requires a UUID --media-id')
        record['native_media_id'] = native_media_id
    elif native_media_id:
        record['native_media_id'] = native_media_id
    dest_rel = out_rel or f'reconcile-{shot_id}-{take}.json'
    dest_path = contained_path(project_resolved, dest_rel, must_exist=False)
    dest_path.parent.mkdir(parents=True, exist_ok=True)
    dest_path.write_text(json.dumps(record, indent=2) + '\n')
    result = {'passed': True, 'record_file': dest_rel, 'record': record, 'applied': False}
    if apply_now:
        sys.path.insert(0, str(ROOT / 'scripts'))
        from flow_reconcile import reconcile
        result['reconciliation'] = reconcile(project_resolved, dest_rel)
        result['applied'] = True
    return result


def prep_review(
    project: Path,
    video_rel: str,
    shot_id: str,
    take: str,
    out_rel: str | None = None,
    fps: float = 2.0,
) -> dict:
    project_resolved = project.resolve()
    video_path = contained_path(project_resolved, video_rel, must_exist=True)
    out_dir_rel = out_rel or f'review/{shot_id}-{take}'
    out_dir = contained_path(project_resolved, out_dir_rel, must_exist=False)
    frames_dir = out_dir / 'frames'
    frames_dir.mkdir(parents=True, exist_ok=True)
    probe = probe_media(video_path)
    video_hash = sha256_file(video_path)
    ffmpeg = shutil.which('ffmpeg')
    frames_created = []
    sheet_rel = None
    if ffmpeg:
        subprocess.run(
            [ffmpeg, '-y', '-v', 'error', '-i', str(video_path), '-vf', f'fps={fps}', str(frames_dir / 'frame-%04d.jpg')],
            check=True, capture_output=True, text=True, timeout=60,
        )
        frames_created = sorted(p.name for p in frames_dir.glob('frame-*.jpg'))
        if frames_created:
            cols = min(4, len(frames_created))
            rows = (len(frames_created) + cols - 1) // cols
            sheet = out_dir / 'contact-sheet.jpg'
            subprocess.run(
                [ffmpeg, '-y', '-v', 'error', '-i', str(video_path),
                 '-vf', f'fps={fps},scale=320:-1,tile={cols}x{rows}', '-frames:v', '1', str(sheet)],
                check=True, capture_output=True, text=True, timeout=60,
            )
            if sheet.is_file():
                sheet_rel = str(sheet.relative_to(project_resolved))
    starter_review = {
        'clip_id': shot_id,
        'take': take,
        'file': video_rel,
        'file_sha256': video_hash,
        'observed_range': f'0.0s-{probe.get("duration_seconds", 0):.2f}s',
        'reviewer': '',
        'full_speed_playback_reviewed': False,
        'audio_listened': False,
        'human_accepted': False,
        'sampled_frames_dir': str(frames_dir.relative_to(project_resolved)),
        'sampled_frame_count': len(frames_created),
        'contact_sheet': sheet_rel,
        'probe': probe,
        'scores': {},
        'defects': [],
        'notes': 'Technical decode and sampled frames only. Watch at full speed and listen to audio before scoring.',
    }
    record_path = out_dir / 'review-record.json'
    record_path.write_text(json.dumps(starter_review, indent=2) + '\n')
    return {
        'passed': True,
        'video': video_rel,
        'sha256': video_hash,
        'probe': probe,
        'frames_extracted': len(frames_created),
        'contact_sheet': sheet_rel,
        'review_record': str(record_path.relative_to(project_resolved)),
    }


def create_override(
    project: Path,
    project_url: str,
    authorized_by: str,
    reason: str,
    out_rel: str = 'runtime-override.json',
    enable_input: bool = False,
    enable_dispatch: bool = False,
    allow_localhost: bool = False,
) -> dict:
    project_resolved = project.resolve()
    cleaned_url = validate_project_url(project_url, allow_localhost=allow_localhost)
    if not authorized_by.strip():
        raise ValueError('--authorized-by is required')
    if not reason.strip():
        raise ValueError('--reason is required')
    dest = contained_path(project_resolved, out_rel, must_exist=False)
    payload = {
        'version': 1,
        'synthetic': False,
        'project_url': cleaned_url,
        'live_input_enabled': bool(enable_input),
        'live_dispatch_enabled': bool(enable_dispatch),
        'authorized_by': authorized_by.strip(),
        'reason': reason.strip(),
        'created_at': datetime.now(timezone.utc).isoformat(),
    }
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(payload, indent=2) + '\n')
    return {'passed': True, 'override_file': out_rel, 'override': payload, 'canonical_runtime_changed': False}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT)
    sub = parser.add_subparsers(dest='command', required=True)

    sub.add_parser('doctor', help='Read-only host, Playwriter, extension, and gate diagnostics')

    p_boot = sub.add_parser('bootstrap', help='Attach Playwriter session and load flow_browser_actions.js')
    p_boot.add_argument('--project', type=Path, required=True)
    p_boot.add_argument('--url', required=True)
    p_boot.add_argument('--session', default=None)
    p_boot.add_argument('--tab-group', default='flow')
    p_boot.add_argument('--no-patchright', action='store_true')
    p_boot.add_argument('--runtime-override', default=None)
    p_boot.add_argument('--allow-localhost', action='store_true')

    p_insp = sub.add_parser('inspect', help='Read-only project URL, quote, and grid asset inventory')
    p_insp.add_argument('--session', required=True)
    p_insp.add_argument('--project', type=Path, required=True)
    p_insp.add_argument('--runtime-override', default=None)
    p_insp.add_argument('--save', action='store_true')

    p_stage = sub.add_parser('stage', help='Stage prompt, optional image attach, and profile (dry-run by default)')
    p_stage.add_argument('--session', required=True)
    p_stage.add_argument('--project', type=Path, required=True)
    p_stage.add_argument('--approval', required=True)
    p_stage.add_argument('--shot', required=True)
    p_stage.add_argument('--option-name', default=None)
    p_stage.add_argument('--execute', action='store_true')
    p_stage.add_argument('--runtime-override', default=None)

    p_prep = sub.add_parser('prepare', help='Run op.prepareSubmission dry-run check against live DOM')
    p_prep.add_argument('--session', required=True)
    p_prep.add_argument('--project', type=Path, required=True)
    p_prep.add_argument('--approval', required=True)
    p_prep.add_argument('--shot', required=True)
    p_prep.add_argument('--runtime-override', default=None)

    p_sub = sub.add_parser('submit', help='Run op.submitOnce (dry-run unless --execute with valid approval and gate)')
    p_sub.add_argument('--session', required=True)
    p_sub.add_argument('--project', type=Path, required=True)
    p_sub.add_argument('--approval', required=True)
    p_sub.add_argument('--shot', required=True)
    p_sub.add_argument('--execute', action='store_true')
    p_sub.add_argument('--runtime-override', default=None)

    p_wait = sub.add_parser('wait', help='Passively wait for a new card on the project grid')
    p_wait.add_argument('--session', required=True)
    p_wait.add_argument('--project', type=Path, required=True)
    p_wait.add_argument('--baseline-file', default=None)
    p_wait.add_argument('--timeout', type=int, default=180)
    p_wait.add_argument('--poll', type=int, default=5)
    p_wait.add_argument('--runtime-override', default=None)

    p_dl = sub.add_parser('download', help='Download original MP4 via Blob or CDN and run ffprobe decode check')
    p_dl.add_argument('--session', required=True)
    p_dl.add_argument('--project', type=Path, required=True)
    p_dl.add_argument('--asset', required=True)
    p_dl.add_argument('--out', required=True)
    p_dl.add_argument('--expected-sha256', default=None)
    p_dl.add_argument('--expected-media-id', default=None)
    p_dl.add_argument('--mode', choices=['auto', 'blob', 'cdn'], default='auto')
    p_dl.add_argument('--runtime-override', default=None)

    p_rec = sub.add_parser('prep-reconcile', help='Build a hashed v1 reconciliation record from local files')
    p_rec.add_argument('--project', type=Path, required=True)
    p_rec.add_argument('--approval-id', required=True)
    p_rec.add_argument('--shot', required=True)
    p_rec.add_argument('--take', required=True)
    p_rec.add_argument('--evidence', required=True)
    p_rec.add_argument('--credits', type=float, required=True)
    p_rec.add_argument('--outcome', choices=['completed', 'failed'], required=True)
    p_rec.add_argument('--recorded-by', required=True)
    p_rec.add_argument('--media-id', default=None)
    p_rec.add_argument('--out', default=None)
    p_rec.add_argument('--apply', action='store_true')

    p_rev = sub.add_parser('prep-review', help='Decode-check video, extract frames/contact sheet, and create starter review JSON')
    p_rev.add_argument('--project', type=Path, required=True)
    p_rev.add_argument('--video', required=True)
    p_rev.add_argument('--shot', required=True)
    p_rev.add_argument('--take', required=True)
    p_rev.add_argument('--out', default=None)
    p_rev.add_argument('--fps', type=float, default=2.0)

    p_ovr = sub.add_parser('create-override', help='Create a private project-scoped runtime override file')
    p_ovr.add_argument('--project', type=Path, required=True)
    p_ovr.add_argument('--url', required=True)
    p_ovr.add_argument('--authorized-by', required=True)
    p_ovr.add_argument('--reason', required=True)
    p_ovr.add_argument('--out', default='runtime-override.json')
    p_ovr.add_argument('--enable-input', action='store_true')
    p_ovr.add_argument('--enable-dispatch', action='store_true')
    p_ovr.add_argument('--allow-localhost', action='store_true')

    args = parser.parse_args(argv)
    try:
        if args.command == 'doctor':
            result = doctor(args.root)
        elif args.command == 'bootstrap':
            result = bootstrap_session(
                args.project, args.url, session=args.session, tab_group=args.tab_group,
                patchright=not args.no_patchright, runtime_override=args.runtime_override,
                allow_localhost=args.allow_localhost, root=args.root,
            )
        elif args.command == 'inspect':
            result = inspect_session(args.session, args.project, runtime_override=args.runtime_override, save=args.save)
        elif args.command == 'stage':
            result = stage_shot(
                args.session, args.project, args.approval, args.shot,
                option_name=args.option_name, execute=args.execute, runtime_override=args.runtime_override,
            )
        elif args.command == 'prepare':
            result = prepare_or_submit(
                args.session, args.project, args.approval, args.shot,
                submit=False, execute=False, runtime_override=args.runtime_override,
            )
        elif args.command == 'submit':
            result = prepare_or_submit(
                args.session, args.project, args.approval, args.shot,
                submit=True, execute=args.execute, runtime_override=args.runtime_override,
            )
        elif args.command == 'wait':
            titles: list[str] = []
            if args.baseline_file:
                data = json.loads(contained_path(args.project, args.baseline_file, must_exist=True).read_text())
                assets = data.get('assets') or data.get('inspection', {}).get('assets') or []
                titles = [a['title'] for a in assets if isinstance(a, dict) and 'title' in a]
            result = wait_for_result(
                args.session, args.project, titles, timeout_sec=args.timeout,
                poll_sec=args.poll, runtime_override=args.runtime_override,
            )
        elif args.command == 'download':
            result = download_original(
                args.session, args.project, args.asset, args.out,
                expected_sha256=args.expected_sha256, expected_media_id=args.expected_media_id,
                mode=args.mode, runtime_override=args.runtime_override,
            )
        elif args.command == 'prep-reconcile':
            result = prep_reconcile(
                args.project, args.approval_id, args.shot, args.take, args.evidence,
                args.credits, args.outcome, args.recorded_by, native_media_id=args.media_id,
                out_rel=args.out, apply_now=args.apply,
            )
        elif args.command == 'prep-review':
            result = prep_review(args.project, args.video, args.shot, args.take, out_rel=args.out, fps=args.fps)
        else:
            result = create_override(
                args.project, args.url, args.authorized_by, args.reason,
                out_rel=args.out, enable_input=args.enable_input, enable_dispatch=args.enable_dispatch,
                allow_localhost=args.allow_localhost,
            )
        print(json.dumps(result, indent=2))
        return 0 if result.get('passed', True) else 1
    except (ValueError, KeyError, OSError, RuntimeError, subprocess.SubprocessError) as exc:
        print(json.dumps({'passed': False, 'errors': [str(exc)]}, indent=2))
        return 1


if __name__ == '__main__':
    sys.exit(main())
