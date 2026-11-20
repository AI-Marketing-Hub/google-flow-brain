#!/usr/bin/env bash
set -euo pipefail

target="claude"
custom_path=""
while [ "$#" -gt 0 ]; do
  case "$1" in
    --target) target="${2:?}"; shift 2 ;;
    --path) custom_path="${2:?}"; shift 2 ;;
    -h|--help) echo "Usage: ./uninstall.sh [--target claude|codex|agents|antigravity|gemini|openclaw|portable|custom|all] [--path DIR] (default: claude)"; exit 0 ;;
    *) echo "ERROR: unknown argument: $1" >&2; exit 2 ;;
  esac
done

case "${target}" in codex|claude|agents|antigravity|gemini|openclaw|portable|custom|all) ;; *) echo "ERROR: invalid target" >&2; exit 2 ;; esac
if [ "${target}" = "custom" ] && [ -z "${custom_path}" ]; then
  echo "ERROR: --target custom requires --path" >&2
  exit 2
fi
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

remove_one() {
  local dir="$1"
  if [ -d "${dir}" ]; then
    local backup="${dir}.removed.$(date +%Y%m%dT%H%M%S).$$"
    mv "${dir}" "${backup}"
    echo "Removed active installation; preserved backup at ${backup}"
  else
    echo "Google Flow Studio Brain is not installed at ${dir}"
  fi
}

remove_gemini() {
  local dir="${base_home}/.gemini/google-flow-brain"
  local loader="${base_home}/.gemini/GEMINI.md"
  remove_one "${dir}"
  if [ -f "${loader}" ]; then
    cp "${loader}" "${loader}.backup.$(date +%Y%m%dT%H%M%S).$$"
    "${python_bin}" - "${loader}" <<'PY'
from __future__ import annotations

import re
import sys
from pathlib import Path

path = Path(sys.argv[1])
start = "<!-- google-flow-brain-install:start -->"
end = "<!-- google-flow-brain-install:end -->"
text = path.read_text(encoding="utf-8")
pattern = f"\n*{re.escape(start)}.*?{re.escape(end)}\n*"
new_text = re.sub(pattern, "\n", text, flags=re.S).strip()
if new_text:
    path.write_text(new_text + "\n", encoding="utf-8")
else:
    path.unlink()
PY
    echo "Google Flow Studio Brain Gemini loader cleaned at ${loader}"
  fi
}

if [ "${target}" = "all" ]; then
  for name in codex claude agents antigravity openclaw portable; do
    remove_one "$(target_dir "${name}")"
  done
  remove_gemini
elif [ "${target}" = "gemini" ]; then
  remove_gemini
else
  remove_one "$(target_dir "${target}")"
fi
