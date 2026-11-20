#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'USAGE'
Usage: ./install.sh [--target claude|codex|agents|antigravity|gemini|openclaw|portable|custom|all] [--path DIR]

Installs the Google Flow Studio Brain skill surface.
Default target: claude (~/.claude/skills/google-flow-brain).
Use --target antigravity for Antigravity (~/.gemini/config/skills/google-flow-brain).
Use --target custom --path <agent-skill-root> for Hermes or another runtime
when its official skill root is known.
Set GOOGLE_FLOW_BRAIN_INSTALL_HOME to test against a temporary home directory.
USAGE
}

target="claude"
custom_path=""
while [ "$#" -gt 0 ]; do
  case "$1" in
    --target) target="${2:?}"; shift 2 ;;
    --path) custom_path="${2:?}"; shift 2 ;;
    -h|--help) usage; exit 0 ;;
    *) echo "ERROR: unknown argument: $1" >&2; usage >&2; exit 2 ;;
  esac
done

case "${target}" in codex|claude|agents|antigravity|gemini|openclaw|portable|custom|all) ;; *) echo "ERROR: invalid target" >&2; exit 2 ;; esac
if [ "${target}" = "custom" ] && [ -z "${custom_path}" ]; then
  echo "ERROR: --target custom requires --path" >&2
  exit 2
fi

source_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
base_home="${GOOGLE_FLOW_BRAIN_INSTALL_HOME:-${HOME}}"

python_bin="${PYTHON_BIN:-}"
if [ -z "${python_bin}" ]; then
  for candidate in python3 python; do
    if command -v "${candidate}" >/dev/null 2>&1; then python_bin="${candidate}"; break; fi
  done
fi
if [ -z "${python_bin}" ]; then
  echo "ERROR: no python3 interpreter on PATH; set PYTHON_BIN" >&2
  exit 1
fi

target_dir() {
  case "$1" in
    codex) echo "${base_home}/.codex/skills/google-flow-brain" ;;
    claude) echo "${base_home}/.claude/skills/google-flow-brain" ;;
    agents) echo "${base_home}/.agents/skills/google-flow-brain" ;;
    antigravity) echo "${base_home}/.gemini/config/skills/google-flow-brain" ;;
    openclaw) echo "${base_home}/.openclaw/skills/google-flow-brain" ;;
    portable) echo "${base_home}/.agent-skills/google-flow-brain" ;;
    custom) echo "${custom_path%/}/google-flow-brain" ;;
  esac
}

copy_tree() {
  local src="$1" dest="$2"
  mkdir -p "${dest}"
  (cd "${src}" && find . -type f ! -path '*/__pycache__/*' ! -name '*.pyc' -print0 | while IFS= read -r -d '' file; do
    mkdir -p "${dest}/$(dirname "${file}")"
    cp "${file}" "${dest}/${file}"
  done)
}

install_one() {
  local dest="$1"
  "${python_bin}" "${source_dir}/scripts/install_runtime.py" --dest "${dest}"
  chmod -R go-rwx "${dest}"
  echo "Google Flow Studio Brain installed to ${dest}"
}

install_gemini() {
  local dest="${base_home}/.gemini/google-flow-brain"
  local loader="${base_home}/.gemini/GEMINI.md"
  install_one "${dest}"
  mkdir -p "$(dirname "${loader}")"
  if [ -f "${loader}" ]; then
    cp "${loader}" "${loader}.backup.$(date +%Y%m%dT%H%M%S).$$"
  fi
  "${python_bin}" - "${loader}" "@./google-flow-brain/GEMINI.md" <<'PY'
from __future__ import annotations

import re
import sys
from pathlib import Path

path = Path(sys.argv[1])
import_line = sys.argv[2]
start = "<!-- google-flow-brain-install:start -->"
end = "<!-- google-flow-brain-install:end -->"
block = f"{start}\n{import_line}\n{end}"
text = path.read_text(encoding="utf-8") if path.exists() else ""
pattern = f"{re.escape(start)}.*?{re.escape(end)}"
if re.search(pattern, text, flags=re.S):
    text = re.sub(pattern, block, text, flags=re.S)
else:
    text = (text.rstrip() + "\n\n" + block + "\n").lstrip()
path.write_text(text, encoding="utf-8")
PY
  echo "Google Flow Studio Brain Gemini loader updated at ${loader}"
}

if [ "${target}" = "all" ]; then
  for name in codex claude agents antigravity openclaw portable; do
    install_one "$(target_dir "${name}")"
  done
  install_gemini
elif [ "${target}" = "gemini" ]; then
  install_gemini
else
  install_one "$(target_dir "${target}")"
fi
