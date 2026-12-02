"""Unit tests to check file classification, safety, portability, and collisions."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from study_organizer.core import categorize_file, organize_files, unique_destination


class FileOrganizerTests(unittest.TestCase):
    def test_classify_extension_is_case_insensitive(self):
        self.assertEqual(categorize_file("Report.PDF"), "Documents")
        self.assertEqual(categorize_file("analysis.IPYNB"), "Code")
        self.assertEqual(categorize_file("sales.csv"), "Data")
        self.assertEqual(categorize_file("mystery"), "Other")

    def test_dry_run_does_not_move_or_make_output(self):
        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            inbox = root / "inbox"
            inbox.mkdir()
            (inbox / "notes.txt").write_text("hello", encoding="utf-8")
            result = organize_files(inbox, root / "out", dry_run=True)
            self.assertEqual(len(result), 1)
            self.assertEqual(result[0].status, "preview")
            self.assertTrue((inbox / "notes.txt").exists())
            self.assertFalse((root / "out").exists())

    def test_moves_into_expected_folder_and_does_not_overwrite(self):
        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            inbox = root / "inbox"
            dest = root / "out"
            inbox.mkdir()
            (dest / "Documents").mkdir(parents=True)
            (dest / "Documents" / "notes.txt").write_text("old", encoding="utf-8")
            (inbox / "notes.txt").write_text("new", encoding="utf-8")
            operations = organize_files(inbox, dest)
            self.assertEqual(operations[0].status, "moved")
            self.assertEqual((dest / "Documents" / "notes.txt").read_text(), "old")
            self.assertEqual((dest / "Documents" / "notes (1).txt").read_text(), "new")
            self.assertFalse((inbox / "notes.txt").exists())

    def test_ignores_directories_and_hidden_files(self):
        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            inbox = root / "inbox"
            inbox.mkdir()
            (inbox / ".secret.csv").write_text("skip", encoding="utf-8")
            (inbox / "nested").mkdir()
            (inbox / "nested" / "file.csv").write_text("skip", encoding="utf-8")
            (inbox / "data.csv").write_text("keep", encoding="utf-8")
            results = organize_files(inbox, root / "out")
            self.assertEqual(len(results), 1)
            self.assertTrue((inbox / ".secret.csv").exists())
            self.assertTrue((inbox / "nested" / "file.csv").exists())

    def test_dry_run_resolves_duplicate_planned_names(self):
        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            directory = root / "dest"
            first = unique_destination(directory, "a.txt", reserved := set())
            second = unique_destination(directory, "a.txt", reserved)
            self.assertNotEqual(first, second)
            self.assertEqual(second.name, "a (1).txt")

    def test_missing_inbox_raises(self):
        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            with self.assertRaises(FileNotFoundError):
                organize_files(root / "missing", root / "out")

    def test_equal_paths_rejected(self):
        with TemporaryDirectory() as temporary:
            path = Path(temporary)
            with self.assertRaises(ValueError):
                organize_files(path, path)

    def test_path_traversal_rejected(self):
        with self.assertRaises(ValueError):
            unique_destination(Path("sorted"), "../bad.txt")


if __name__ == "__main__":
    unittest.main()
