"""Independent logging and analytics tests."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from study_organizer.usage import (
    append_record, daily_usage, estimate_saved_seconds, load_records, summarize,
)


class UsageTests(unittest.TestCase):
    def test_savings_subtracts_runtime(self):
        self.assertEqual(estimate_saved_seconds(12, 5, 40), 475)
        self.assertEqual(estimate_saved_seconds(0, 6, 40), 0)
        self.assertEqual(estimate_saved_seconds(1, 90, 40), 0)

    def test_negative_inputs_rejected(self):
        with self.assertRaises(ValueError):
            estimate_saved_seconds(-1, 0, 40)

    def test_file_roundtrip(self):
        with TemporaryDirectory() as temporary:
            log = Path(temporary) / "logs" / "usage.jsonl"
            append_record(log, {"status": "success", "files_moved": 2})
            append_record(log, {"status": "preview", "files_moved": 0})
            loaded = load_records(log)
            self.assertEqual(len(loaded), 2)
            self.assertEqual(loaded[0]["files_moved"], 2)

    def test_missing_log_is_empty(self):
        with TemporaryDirectory() as temporary:
            self.assertEqual(load_records(Path(temporary) / "missing.jsonl"), [])

    def test_bad_log_is_error(self):
        with TemporaryDirectory() as temporary:
            log = Path(temporary) / "bad.jsonl"
            log.write_text("not json\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                load_records(log)

    def test_preview_and_errors_do_not_count_as_success(self):
        examples = [
            {"status": "preview", "timestamp": "2026-12-02T09:00:00+00:00", "files_moved": 0},
            {"status": "success", "timestamp": "2026-12-02T10:00:00+00:00", "files_moved": 2,
             "elapsed_seconds": 2.0, "manual_seconds_per_file": 40},
            {"status": "error", "timestamp": "2026-12-02T11:00:00+00:00", "files_moved": 0},
        ]
        summary = summarize(examples)
        self.assertEqual(summary["total_logged_runs"], 3)
        self.assertEqual(summary["successful_runs"], 1)
        self.assertEqual(summary["failed_runs"], 1)
        self.assertEqual(summary["preview_runs"], 1)
        self.assertEqual(summary["files_moved"], 2)
        self.assertEqual(summary["seconds_saved"], 78)
        self.assertEqual(daily_usage(examples)[0]["runs"], 1)
        self.assertEqual(daily_usage(examples)[0]["minutes_saved"], 1.3)


if __name__ == "__main__":
    unittest.main()
