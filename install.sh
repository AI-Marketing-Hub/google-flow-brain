#!/usr/bin/env bash
set -euo pipefail

python_bin="${PYTHON_BIN:-}"
if [ -z "${python_bin}" ]; then
  for candidate in python3 python; do
    if command -v "${candidate}" >/dev/null 2>&1; then python_bin="${candidate}"; break; fi
  done
fi
if [ -z "${python_bin}" ]; then
  echo "ERROR: Python 3.11 or newer is required; set PYTHON_BIN." >&2
  exit 1
fi

exec "${python_bin}" "$(dirname "${BASH_SOURCE[0]}")/scripts/install_runtime.py" "$@"
