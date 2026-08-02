#!/usr/bin/env python3
"""Exercise the SessionStart command Codex selects on native Windows."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile


ROOT = Path(
    os.environ.get("ER_PLUGIN_TEST_ROOT", Path(__file__).resolve().parent.parent)
).resolve()
MANIFEST = ROOT / "hooks" / "hooks.json"
ERVAULT = ROOT / "bin" / "ervault"


def fail(message, result=None):
    if result is not None:
        message += (
            f"\nexit: {result.returncode}"
            f"\nstdout: {result.stdout!r}"
            f"\nstderr: {result.stderr!r}"
        )
    raise AssertionError(message)


def run_hook(command, payload, env):
    return subprocess.run(
        command,
        input=json.dumps(payload),
        text=True,
        capture_output=True,
        shell=True,
        env=env,
        check=False,
    )


def assert_hit(command, env, root_variable):
    result = run_hook(
        command,
        {
            "session_id": "SID-WINDOWS-42",
            "source": "resume",
            "hook_event_name": "SessionStart",
        },
        env,
    )
    if result.returncode != 0:
        fail(f"SessionStart failed with only {root_variable} set", result)
    try:
        output = json.loads(result.stdout)
        context = output["hookSpecificOutput"]["additionalContext"]
    except (json.JSONDecodeError, KeyError, TypeError) as exc:
        fail(f"SessionStart returned invalid hook output: {exc}", result)
    if "WindowsHook" not in context or "HANDOFF.md" not in context:
        fail("SessionStart did not inject the saved handoff", result)


def main():
    if os.name != "nt":
        print("SKIP (Windows only)")
        return

    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    hook = manifest["hooks"]["SessionStart"][0]["hooks"][0]
    command = hook.get("commandWindows")
    if not command:
        fail("SessionStart hook has no native Windows command")

    with tempfile.TemporaryDirectory() as vault:
        base_env = os.environ.copy()
        base_env["ER_VAULT_DIR"] = vault
        subprocess.run(
            [
                sys.executable,
                str(ERVAULT),
                "add",
                "--name",
                "WindowsHook",
                "--agent",
                "codex",
                "--id",
                "SID-WINDOWS-42",
                "--cwd",
                str(ROOT),
                "--branch",
                "main",
                "--oneliner",
                "native Windows hook test",
            ],
            env=base_env,
            check=True,
            capture_output=True,
            text=True,
        )
        (Path(vault) / "WindowsHook" / "HANDOFF.md").write_text(
            "# Windows hook handoff\n", encoding="utf-8"
        )

        for root_variable in ("PLUGIN_ROOT", "CLAUDE_PLUGIN_ROOT"):
            env = base_env.copy()
            env.pop("PLUGIN_ROOT", None)
            env.pop("CLAUDE_PLUGIN_ROOT", None)
            env[root_variable] = str(ROOT)
            assert_hit(command, env, root_variable)

        miss = run_hook(
            command,
            {"session_id": "UNKNOWN", "source": "startup"},
            env,
        )
        if miss.returncode != 0 or miss.stdout:
            fail("SessionStart miss must be silent and successful", miss)

        compact = run_hook(
            command,
            {"session_id": "SID-WINDOWS-42", "source": "compact"},
            env,
        )
        if compact.returncode != 0 or compact.stdout:
            fail("SessionStart compact event must be ignored", compact)

    print("PASS")


if __name__ == "__main__":
    main()
