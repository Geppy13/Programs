"""Integration test executes the actual command-line program with temporary paths."""

import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]


class IntegrationTests(unittest.TestCase):
    def test_cli_runs_on_separate_workspace_and_logs(self):
        with TemporaryDirectory() as temporary:
            directory = Path(temporary)
            inbox = directory / "inbox"
            inbox.mkdir()
            (inbox / "input.csv").write_text("x\n1\n", encoding="utf-8")
            output = directory / "output"
            log = directory / "usage.jsonl"
            command = [
                sys.executable, str(ROOT / "run_organizer.py"), "--once",
                "--inbox", str(inbox), "--output", str(output), "--log", str(log),
            ]
            result = subprocess.run(command, capture_output=True, text=True, check=True, cwd=ROOT)
            self.assertIn("Moved 1 files", result.stdout)
            self.assertTrue((output / "Data" / "input.csv").exists())
            record = json.loads(log.read_text(encoding="utf-8").splitlines()[0])
            self.assertEqual(record["files_moved"], 1)
            self.assertEqual(record["status"], "success")

    def test_schedule_preview_only(self):
        process = subprocess.run([sys.executable, str(ROOT / "install_schedule.py"), "--show"],
                                 capture_output=True, text=True, check=True, cwd=ROOT)
        self.assertTrue("cron entry" in process.stdout or "Windows Task Scheduler" in process.stdout)


if __name__ == "__main__":
    unittest.main()
