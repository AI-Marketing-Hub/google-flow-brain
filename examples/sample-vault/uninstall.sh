#!/usr/bin/env bash
set -euo pipefail

exec "${BASH}" "$(dirname "${BASH_SOURCE[0]}")/install.sh" --uninstall "$@"
