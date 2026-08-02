#!/usr/bin/env python3
"""Cross-platform regression tests for vault data integrity."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(
    os.environ.get("ER_PLUGIN_TEST_ROOT", Path(__file__).resolve().parent.parent)
).resolve()
ERVAULT = ROOT / "bin" / "ervault"


class ErvaultReliabilityTests(unittest.TestCase):
    def setUp(self):
        self._temporary_directory = tempfile.TemporaryDirectory()
        self.vault = Path(self._temporary_directory.name)
        self.environment = os.environ.copy()
        self.environment["ER_VAULT_DIR"] = str(self.vault)

    def tearDown(self):
        self._temporary_directory.cleanup()

    def run_ervault(self, *arguments, input_text=None):
        return subprocess.run(
            [sys.executable, str(ERVAULT), *arguments],
            input=input_text,
            text=True,
            capture_output=True,
            env=self.environment,
            check=False,
        )

    def add(self, name, session_id):
        return self.run_ervault(
            "add",
            "--name",
            name,
            "--agent",
            "codex",
            "--id",
            session_id,
            "--cwd",
            str(ROOT),
            "--branch",
            "main",
            "--oneliner",
            f"handoff for {name}",
        )

    def test_corrupt_index_is_preserved_and_rebuilt_from_metadata(self):
        created = self.add("RecoverMe", "RECOVER-1")
        self.assertEqual(created.returncode, 0, created.stderr)
        (self.vault / "index.json").write_text("{broken", encoding="utf-8")

        listed = self.run_ervault("list")

        self.assertEqual(listed.returncode, 0, listed.stderr)
        self.assertEqual(
            [row["name"] for row in json.loads(listed.stdout)],
            ["RecoverMe"],
        )
        backups = list(self.vault.glob("index.json.corrupt-*"))
        self.assertEqual(len(backups), 1)
        self.assertEqual(backups[0].read_text(encoding="utf-8"), "{broken")
        repaired = json.loads((self.vault / "index.json").read_text(encoding="utf-8"))
        self.assertEqual(repaired["sessions"][0]["id"], "RECOVER-1")

    def test_concurrent_adds_preserve_every_session(self):
        processes = []
        expected_names = {f"Parallel_{number}" for number in range(16)}
        for number in range(16):
            command = [
                sys.executable,
                str(ERVAULT),
                "add",
                "--name",
                f"Parallel_{number}",
                "--agent",
                "codex",
                "--id",
                f"PARALLEL-{number}",
                "--cwd",
                str(ROOT),
                "--branch",
                "main",
                "--oneliner",
                f"parallel handoff {number}",
            ]
            processes.append(
                subprocess.Popen(
                    command,
                    text=True,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    env=self.environment,
                )
            )

        results = [process.communicate(timeout=20) for process in processes]
        failures = [
            (process.returncode, stdout, stderr)
            for process, (stdout, stderr) in zip(processes, results)
            if process.returncode != 0
        ]
        self.assertEqual(failures, [])

        listed = self.run_ervault("list")
        self.assertEqual(listed.returncode, 0, listed.stderr)
        actual_names = {row["name"] for row in json.loads(listed.stdout)}
        self.assertEqual(actual_names, expected_names)

    def test_session_start_uses_newest_name_for_duplicate_session_id(self):
        older = self.add("OlderName", "SHARED-ID")
        newer = self.add("NewerName", "SHARED-ID")
        self.assertEqual(older.returncode, 0, older.stderr)
        self.assertEqual(newer.returncode, 0, newer.stderr)

        hook = self.run_ervault(
            "hook-session-start",
            input_text=json.dumps({"session_id": "SHARED-ID", "source": "resume"}),
        )

        self.assertEqual(hook.returncode, 0, hook.stderr)
        context = json.loads(hook.stdout)["hookSpecificOutput"]["additionalContext"]
        self.assertIn("NewerName", context)
        self.assertNotIn("OlderName", context)


if __name__ == "__main__":
    unittest.main()
