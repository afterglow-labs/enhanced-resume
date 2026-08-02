---
name: continue
description: Use when the user wants to resume, reopen, or choose a session saved in the Enhanced Resume vault.
argument-hint: [name]
allowed-tools: Bash
---

# Choose and resume a vaulted session

A slash command runs inside the CURRENT session and cannot swap it for another —
true resume is a CLI action. So surface the exact command and copy it.

## Locate the vault CLI

Resolve one absolute `<ervault>` path before doing anything else:

1. Start from the directory containing this `SKILL.md`; its plugin root is two
   levels up. Use `<plugin-root>/bin/ervault` when it exists.
2. Otherwise check `CLAUDE_PLUGIN_ROOT` and `PLUGIN_ROOT`.
3. Otherwise find the newest `*/enhanced-resume/*/bin/ervault` below
   `~/.codex/plugins/cache` or `~/.claude/plugins/cache`.
4. Finally try `command -v ervault`. If nothing exists, report a clear
   installation error and stop.

## Choose

If `$ARGUMENTS` is empty:

1. Run `python3 "<ervault>" list`.
2. If the returned JSON array is empty, say the vault is empty and stop.
3. Show the saved session names newest first as a numbered list. Ask the user to
   reply with a number or exact name, then stop and wait for the reply.
4. If the selection is a number, resolve it against the numbered list just
   shown. If it is invalid or that list is unavailable, show the current list
   again instead of guessing.

When `$ARGUMENTS` contains a name, or the user has selected a session from the
list, store the exact resolved name as `name`, then:

1. Run `python3 "<ervault>" resume "$name" --print-only` and capture its one-line
   output as `line`.
   Exit 1 means the name is unknown; show stderr, which lists near matches, and
   stop.
2. Print `line`, then copy it with a verified native clipboard tool:
   - Windows PowerShell: `Set-Clipboard -Value $line`
   - macOS: `pbcopy`
   - Linux/WSL: `wl-copy`, falling back to `xclip -selection clipboard`
   If no clipboard tool succeeds, say so; do not claim it was copied.
3. Tell the user to paste it in a terminal to resume. Claude Code chooses full
   transcript versus summary through its load options. Codex resume commands
   already carry the handoff prompt.
