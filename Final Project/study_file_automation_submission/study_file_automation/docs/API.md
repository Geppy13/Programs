# Python library reference

Import from `study_organizer`. Core and metrics code can be tested without Streamlit or internet access.

```python
from pathlib import Path
from study_organizer import categorize_file, organize_files, load_records, summarize

print(categorize_file("week4.ipynb"))  # Code
records = load_records(Path("workspace/logs/usage.jsonl"))
print(summarize(records)["successful_runs"])
```

## Functions (more than four required)

| Function | Module | Input | Return / behavior |
|---|---|---|---|
| `categorize_file(filename)` | `core.py` | File name (`str`) | `Documents`, `Code`, `Data`, `Images`, `Presentations`, `Archives`, or `Other` (`str`) |
| `unique_destination(folder, filename, reserved=None)` | `core.py` | Output folder (`Path`), file name | Safe `Path`, with numeric suffix when a name is taken |
| `organize_files(inbox, destination_root, dry_run=False)` | `core.py` | Input/output directories | List of `MoveResult` objects; preview or move files |
| `estimate_saved_seconds(files_moved, elapsed_seconds, manual_seconds_per_file=40)` | `usage.py` | Number of files and time values | Nonnegative estimate of saved seconds (`float`) |
| `append_record(log_path, record)` | `usage.py` | JSONL path, dictionary | Append one JSON event |
| `load_records(log_path)` | `usage.py` | JSONL path | List of parsed log events |
| `summarize(records)` | `usage.py` | Log records | Aggregate counts and duration totals |
| `daily_usage(records)` | `usage.py` | Log records | Date-sorted list of counts and minutes saved |

`MoveResult`: immutable data object with `filename`, `category`, `destination`, and `status` attributes plus `.to_dict()` for JSON storage.

## File classes

- Documents: `.pdf`, `.doc`, `.docx`, `.txt`, `.md`, `.rtf`
- Code: `.py`, `.ipynb`, `.js`, `.html`, `.css`, `.java`, `.cpp`, `.sql`
- Data: `.csv`, `.json`, `.xml`, `.xlsx`, `.xls`, `.tsv`
- Images: `.png`, `.jpg`, `.jpeg`, `.gif`, `.webp`, `.svg`
- Presentations: `.ppt`, `.pptx`, `.odp`
- Archives: `.zip`, `.tar`, `.gz`, `.7z`
- Other: any other extension

## Errors and safety

`organize_files` raises `FileNotFoundError` for a missing input directory and `ValueError` for identical input/output directories. Existing output files are retained; collision names get numeric suffixes. Hidden files, symlinks, and nested folders are ignored. `load_records` raises `ValueError` if a log contains malformed JSON to prevent unnoticed statistics errors. `estimate_saved_seconds` rejects negative values and clamps results to zero.

## Log record schema

Each run appends one JSON object with these fields:

```json
{
  "run_id": "example-run-id",
  "timestamp": "2026-12-02T12:00:00+00:00",
  "status": "success",
  "files_moved": 13,
  "files_previewed": 0,
  "elapsed_seconds": 0.12,
  "manual_seconds_per_file": 40.0,
  "seconds_saved": 519.88,
  "operations": []
}
```

`status` is `success`, `preview`, or `error`. On preview runs, `files_moved` remains zero. On errors, `error` provides an explanation. `seconds_saved` is zero for preview/error events.

## Running doctests

```bash
python -m doctest -v study_organizer/core.py study_organizer/usage.py
```

Doctests exercise classification, collision behavior, dry-run safety, log roundtrip, and aggregation. Run `python -m unittest discover -s tests -v` for additional edge cases and full command-line integration.
