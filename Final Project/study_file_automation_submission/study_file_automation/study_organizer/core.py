"""The core organizer library.

The functions are safe to run on a temporary test directory and do not require
internet access, personal paths, or credentials.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
import shutil


FILE_TYPES = {
    "Documents": {".pdf", ".doc", ".docx", ".txt", ".md", ".rtf"},
    "Code": {".py", ".ipynb", ".js", ".html", ".css", ".java", ".cpp", ".sql"},
    "Data": {".csv", ".json", ".xml", ".xlsx", ".xls", ".tsv"},
    "Images": {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg"},
    "Presentations": {".ppt", ".pptx", ".odp"},
    "Archives": {".zip", ".tar", ".gz", ".7z"},
}


@dataclass(frozen=True)
class MoveResult:
    """A planned or completed single-file operation."""

    filename: str
    category: str
    destination: str
    status: str  # "moved" or "preview"

    def to_dict(self) -> dict[str, str]:
        """Convert this result into JSON-friendly values."""
        return asdict(self)


def categorize_file(filename: str) -> str:
    """Return the category for a file extension, or ``Other``.

    Categories are intentionally independent of the operating system.

    >>> categorize_file("lecture_notes.pdf")
    'Documents'
    >>> categorize_file("analysis.ipynb")
    'Code'
    >>> categorize_file("grades.csv")
    'Data'
    >>> categorize_file("mystery.abc")
    'Other'
    """
    extension = Path(filename).suffix.lower()
    for category, extensions in FILE_TYPES.items():
        if extension in extensions:
            return category
    return "Other"


def unique_destination(folder: Path, filename: str, reserved: set[str] | None = None) -> Path:
    """Choose a destination without overwriting an existing file.

    Collisions get numbered suffixes. ``reserved`` can also protect paths
    planned during a dry-run. The function itself does not create files.

    >>> from pathlib import Path
    >>> unique_destination(Path("sorted"), "notes.pdf").name
    'notes.pdf'
    """
    if Path(filename).name != filename or filename in ("", ".", ".."):
        raise ValueError("filename must be a plain filename, not a path")
    reserved = reserved if reserved is not None else set()
    candidate = folder / filename
    stem, suffix = Path(filename).stem, Path(filename).suffix
    counter = 1
    while candidate.exists() or str(candidate).casefold() in reserved:
        candidate = folder / f"{stem} ({counter}){suffix}"
        counter += 1
    reserved.add(str(candidate).casefold())
    return candidate


def organize_files(inbox: Path, destination_root: Path, dry_run: bool = False) -> list[MoveResult]:
    """Organize top-level inbox files by type and return their operations.

    Existing files are never overwritten or deleted. Directories, symbolic
    links, and dotfiles are skipped. Subdirectories are not scanned.

    >>> from tempfile import TemporaryDirectory
    >>> with TemporaryDirectory() as temporary:
    ...     root = Path(temporary)
    ...     inbox = root / "inbox"
    ...     inbox.mkdir()
    ...     _ = (inbox / "notes.txt").write_text("example", encoding="utf-8")
    ...     operations = organize_files(inbox, root / "organized", dry_run=True)
    ...     (operations[0].category, operations[0].status, (inbox / "notes.txt").exists())
    ('Documents', 'preview', True)
    """
    inbox = Path(inbox).expanduser().resolve()
    destination_root = Path(destination_root).expanduser().resolve()
    if not inbox.is_dir():
        raise FileNotFoundError(f"Inbox folder not found: {inbox}")
    if inbox == destination_root:
        raise ValueError("Inbox and destination folders must differ")

    operations: list[MoveResult] = []
    reserved: set[str] = set()
    for source in sorted(inbox.iterdir(), key=lambda item: item.name.casefold()):
        if source.name.startswith(".") or source.is_symlink() or not source.is_file():
            continue
        category = categorize_file(source.name)
        folder = destination_root / category
        destination = unique_destination(folder, source.name, reserved)
        if dry_run:
            status = "preview"
        else:
            folder.mkdir(parents=True, exist_ok=True)
            shutil.move(str(source), str(destination))
            status = "moved"
        operations.append(
            MoveResult(
                filename=source.name,
                category=category,
                destination=str(destination),
                status=status,
            )
        )
    return operations
