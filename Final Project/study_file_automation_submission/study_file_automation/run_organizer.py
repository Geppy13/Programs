"""Automate a study/IT inbox and record each invocation as a JSONL event."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
from pathlib import Path
import time
from uuid import uuid4

from study_organizer.core import organize_files
from study_organizer.usage import append_record, estimate_saved_seconds

BASE_DIR = Path(__file__).resolve().parent


def run_once(inbox: Path, output: Path, log: Path, dry_run: bool = False,
             manual_seconds_per_file: float = 40.0) -> dict:
    """Organize files, persist one run event, and return a result dictionary."""
    if manual_seconds_per_file < 0:
        raise ValueError("--manual-seconds-per-file must be >= 0")
    started = time.perf_counter()
    result = {
        "run_id": str(uuid4()),
        "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "status": "preview" if dry_run else "success",
        "files_moved": 0,
        "files_previewed": 0,
        "elapsed_seconds": 0.0,
        "manual_seconds_per_file": float(manual_seconds_per_file),
        "operations": [],
    }
    try:
        operations = organize_files(inbox, output, dry_run=dry_run)
        result["operations"] = [item.to_dict() for item in operations]
        result["files_previewed" if dry_run else "files_moved"] = len(operations)
    except Exception as error:
        result["status"] = "error"
        result["error"] = f"{type(error).__name__}: {error}"
        raise
    finally:
        result["elapsed_seconds"] = round(time.perf_counter() - started, 4)
        result["seconds_saved"] = (
            estimate_saved_seconds(result["files_moved"], result["elapsed_seconds"], manual_seconds_per_file)
            if result["status"] == "success" else 0.0
        )
        append_record(log, result)
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inbox", type=Path, default=BASE_DIR / "workspace" / "inbox")
    parser.add_argument("--output", type=Path, default=BASE_DIR / "workspace" / "organized")
    parser.add_argument("--log", type=Path, default=BASE_DIR / "workspace" / "logs" / "usage.jsonl")
    parser.add_argument("--manual-seconds-per-file", type=float, default=40.0,
                        help="Assumed manual sorting time; change after timing yourself")
    parser.add_argument("--dry-run", action="store_true", help="Preview without moving files")
    parser.add_argument("--once", action="store_true", help="Explicit single invocation for system schedulers")
    args = parser.parse_args()
    result = run_once(args.inbox, args.output, args.log, args.dry_run, args.manual_seconds_per_file)
    label = "Previewed" if args.dry_run else "Moved"
    count = result["files_previewed"] if args.dry_run else result["files_moved"]
    print(f"{label} {count} files; runtime {result['elapsed_seconds']:.3f}s; "
          f"estimated time saved {result['seconds_saved']/60:.2f} minutes")
    for operation in result["operations"]:
        print(f"  [{operation['category']}] {operation['filename']} -> {operation['destination']}")
    print(f"Run record saved: {args.log}")


if __name__ == "__main__":
    main()
