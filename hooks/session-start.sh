#!/usr/bin/env bash
# POSIX wrapper for the cross-platform SessionStart implementation in ervault.
set -euo pipefail
root=${CLAUDE_PLUGIN_ROOT:-${PLUGIN_ROOT:-}}
[ -n "$root" ] || exit 0
exec python3 "$root/bin/ervault" hook-session-start
