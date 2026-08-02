#!/usr/bin/env bash
set -euo pipefail

root="${ER_PLUGIN_TEST_ROOT:-$(cd "$(dirname "$0")/.." && pwd)}"
skill="$root/skills/continue/SKILL.md"
sessions_skill="$root/skills/sessions/SKILL.md"
fail=0

expect_text() {
  local pattern="$1"
  local file="$2"
  local message="$3"
  grep -Fq -- "$pattern" "$file" || { echo "FAIL: $message"; fail=1; }
}

# An empty Codex invocation must branch to vault discovery instead of passing an
# empty positional name to `ervault resume`, which argparse rejects.
expect_text 'argument-hint: [name]' "$skill" 'continue still advertises a required name'
expect_text 'If `$ARGUMENTS` is empty' "$skill" 'continue has no empty-argument branch'
expect_text 'number or exact name' "$skill" 'continue does not offer numbered and named choices'
expect_text 'If the selection is a number' "$skill" 'continue does not resolve numbered choices'

for file in "$skill" "$sessions_skill"; do
  expect_text 'directory containing this `SKILL.md`' "$file" "$(basename "$(dirname "$file")") does not prefer its own plugin root"
  expect_text '~/.codex/plugins/cache' "$file" "$(basename "$(dirname "$file")") cannot discover a Codex cache install"
  expect_text '~/.claude/plugins/cache' "$file" "$(basename "$(dirname "$file")") cannot discover a Claude cache install"
done

expect_text 'Set-Clipboard' "$skill" 'continue has no Windows PowerShell clipboard path'
expect_text '`pbcopy`' "$skill" 'continue has no macOS clipboard path'
expect_text '`wl-copy`' "$skill" 'continue has no Linux clipboard path'
expect_text 'do not claim it was copied' "$skill" 'continue can falsely claim clipboard success'

if grep -Fq -- 'resume "$ARGUMENTS" --print-only' "$skill"; then
  echo 'FAIL: continue still sends empty arguments directly to resume'
  fail=1
fi

[ "$fail" -eq 0 ] && echo "PASS" || exit 1
