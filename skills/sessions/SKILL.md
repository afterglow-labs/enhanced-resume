---
name: sessions
description: Use when the user wants to list, inspect, or choose among sessions saved in the Enhanced Resume vault.
allowed-tools: Bash, Read
---

# List vaulted sessions

1. Resolve `<ervault>`. Start from the directory containing this `SKILL.md`;
   its plugin root is two levels up. If that executable is absent, check
   `CLAUDE_PLUGIN_ROOT` and `PLUGIN_ROOT`, then find the newest
   `*/enhanced-resume/*/bin/ervault` below `~/.codex/plugins/cache` or
   `~/.claude/plugins/cache`, and finally try `command -v ervault`. Stop with a
   clear installation error if none exists.
2. Run `python3 "<ervault>" list`.
3. If the array is empty, tell the user the vault is empty and that `/save <name>`
   adds the current session.
4. Otherwise, for each session, also read its handoff at
   `~/.claude/session-vault/<name>/HANDOFF.md` (respect `$ER_VAULT_DIR` if set)
   and extract the FIRST item under `## Open threads` — that is where the
   session left off.
5. Render one short block per session, newest first. The reader is deciding
   "which one do I reopen?", so lead with the left-off state, not past
   accomplishments. Raw ids, agent, and full paths stay out unless asked:

   **`<name>`** — <how long ago, from savedAt> · <last path segment of cwd><` · <branch>` if any>
   <oneliner>
   **Left off:** <first open-threads item compressed to one plain sentence; `no handoff found` if the file is missing>
   **Resume:** `er <name>`
