from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path


PACKAGE = Path(__file__).resolve().parent
REPO = PACKAGE / '_runtime' if (PACKAGE / '_runtime/scripts').is_dir() else PACKAGE.parent
PY = sys.executable


def run_script(script: str, args: list[str]) -> int:
    return subprocess.call([PY, '-B', str(REPO / "scripts" / script), *args])


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="google-flow-brain", description="Operate Google Flow Studio Brain.")
    sub = parser.add_subparsers(dest="command", required=True)
    p_new = sub.add_parser("new")
    p_new.add_argument("client")
    p_new.add_argument("--client-name", default="")
    p_new.add_argument("--owner", default="Daniel Agrici")
    p_new.add_argument("--out-dir", default="~/google-flow-brain-vaults")
    p_ingest = sub.add_parser("ingest")
    p_ingest.add_argument("--vault", required=True)
    p_ingest.add_argument("--file", required=True)
    p_synth = sub.add_parser("synthesize")
    p_synth.add_argument("--vault", required=True)
    p_report = sub.add_parser("report")
    p_report.add_argument("--vault", required=True)
    p_report.add_argument("--out", default="")
    p_report.add_argument("--html-only", action="store_true")
    p_visuals = sub.add_parser("visuals")
    p_visuals.add_argument("--vault", required=True)
    p_lint = sub.add_parser("lint")
    p_lint.add_argument("--vault", required=True)
    p_lint.add_argument("--template", action="store_true")
    p_next = sub.add_parser("next")
    p_next.add_argument("--vault", required=True)
    sub.add_parser("demo")
    sub.add_parser("health")
    sub.add_parser("verify")
    p_preflight = sub.add_parser("preflight")
    p_preflight.add_argument("manifest")
    p_preflight.add_argument("--format", choices=["json", "markdown"], default="json")
    p_review = sub.add_parser("review")
    p_review.add_argument("record")
    p_project = sub.add_parser("project")
    p_project.add_argument("project_args", nargs=argparse.REMAINDER)
    p_operator = sub.add_parser("operator", help="Find and validate UI controls, shortcuts, and Tools; no browser actions")
    p_operator.add_argument("operator_args", nargs=argparse.REMAINDER)
    p_browser = sub.add_parser("browser", help="Playwriter browser runner, diagnostics, download, reconciliation, and review prep")
    p_browser.add_argument("browser_args", nargs=argparse.REMAINDER)
    args = parser.parse_args(argv)
    if args.command == "new":
        call = ["--client", args.client, "--client-name", args.client_name or args.client, "--owner", args.owner, "--out-dir", args.out_dir]
        return run_script("scaffold_vault.py", call)
    if args.command == "ingest":
        return run_script("ingest_source.py", ["--vault", args.vault, "--file", args.file])
    if args.command == "synthesize":
        return run_script("synthesize_brain.py", ["--vault", args.vault])
    if args.command == "report":
        call = ["--vault", args.vault]
        if args.out:
            call += ["--out", args.out]
        if args.html_only:
            call.append("--html-only")
        return run_script("render_brain_report.py", call)
    if args.command == "visuals":
        return run_script("generate_vault_visuals.py", ["--vault", args.vault])
    if args.command == "lint":
        call = ["--vault", args.vault]
        if args.template:
            call.append("--template")
        return run_script("lint_vault.py", call)
    if args.command == "next":
        return run_script("guide_next_action.py", ["--vault", args.vault])
    if args.command == "demo":
        return run_script("build_demo_vault.py", [])
    if args.command == "health":
        return run_script("brain_health.py", [])
    if args.command == "verify":
        return run_script("verify_flow_pack.py", [])
    if args.command == "preflight":
        return run_script("flow_studio.py", [args.manifest, "--format", args.format])
    if args.command == "review":
        return run_script("review_clip.py", [args.record])
    if args.command == "project":
        return run_script("flow_project.py", args.project_args)
    if args.command == "operator":
        return run_script("flow_operator.py", args.operator_args)
    if args.command == "browser":
        return run_script("flow_playwriter.py", args.browser_args)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
