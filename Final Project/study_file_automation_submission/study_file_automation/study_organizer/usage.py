"""JSONL run logging and portable, independently testable analytics."""

from __future__ import annotations

from collections import defaultdict
from datetime import datetime
import json
from pathlib import Path
from typing import Any, Iterable


def estimate_saved_seconds(files_moved: int, elapsed_seconds: float, manual_seconds_per_file: float = 40.0) -> float:
    """Estimate manual time avoided after subtracting computer runtime.

    The manual-time assumption is a configurable estimate, *not* a measured
    fact about any user. Savings are never allowed to become negative.

    >>> estimate_saved_seconds(3, 2.0, 40.0)
    118.0
    >>> estimate_saved_seconds(0, 3.5, 40.0)
    0.0
    """
    if files_moved < 0 or elapsed_seconds < 0 or manual_seconds_per_file < 0:
        raise ValueError("Counts and durations must be nonnegative")
    return round(max(0.0, files_moved * manual_seconds_per_file - elapsed_seconds), 2)


def append_record(log_path: Path, record: dict[str, Any]) -> None:
    """Append one run to a newline-delimited JSON log.

    >>> from tempfile import TemporaryDirectory
    >>> with TemporaryDirectory() as temporary:
    ...     path = Path(temporary) / "runs.jsonl"
    ...     append_record(path, {"status": "success", "files_moved": 2})
    ...     load_records(path)[0]["files_moved"]
    2
    """
    log_path = Path(log_path).expanduser()
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with log_path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n")


def load_records(log_path: Path) -> list[dict[str, Any]]:
    """Read all run logs, or return an empty list for a missing log.

    Malformed log lines raise ``ValueError`` so bad data is not silently
    represented as correct usage statistics.

    >>> load_records(Path("a_log_that_does_not_exist_21982.jsonl"))
    []
    """
    log_path = Path(log_path).expanduser()
    if not log_path.exists():
        return []
    records: list[dict[str, Any]] = []
    with log_path.open("r", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, start=1):
            if not line.strip():
                continue
            try:
                item = json.loads(line)
            except json.JSONDecodeError as error:
                raise ValueError(f"Bad JSON in {log_path}, line {line_number}") from error
            if not isinstance(item, dict):
                raise ValueError(f"Expected JSON object in {log_path}, line {line_number}")
            records.append(item)
    return records


def summarize(records: Iterable[dict[str, Any]]) -> dict[str, Any]:
    """Summarize successful real runs separately from previews and errors.

    >>> summarize([{"status": "success", "files_moved": 3,
    ...             "elapsed_seconds": 2, "manual_seconds_per_file": 40,
    ...             "timestamp": "2026-12-02T12:00:00+00:00"}])["seconds_saved"]
    118.0
    """
    all_records = list(records)
    completed = [entry for entry in all_records if entry.get("status") == "success"]
    moved = sum(max(0, int(entry.get("files_moved", 0))) for entry in completed)
    manual = sum(
        max(0, int(entry.get("files_moved", 0))) * max(0, float(entry.get("manual_seconds_per_file", 40)))
        for entry in completed
    )
    automated = sum(max(0, float(entry.get("elapsed_seconds", 0))) for entry in completed)
    saved = sum(
        estimate_saved_seconds(
            max(0, int(entry.get("files_moved", 0))),
            max(0, float(entry.get("elapsed_seconds", 0))),
            max(0, float(entry.get("manual_seconds_per_file", 40))),
        )
        for entry in completed
    )
    return {
        "total_logged_runs": len(all_records),
        "successful_runs": len(completed),
        "preview_runs": sum(entry.get("status") == "preview" for entry in all_records),
        "failed_runs": sum(entry.get("status") == "error" for entry in all_records),
        "files_moved": moved,
        "manual_seconds_estimated": round(manual, 2),
        "automated_seconds": round(automated, 2),
        "seconds_saved": round(saved, 2),
        "last_run": max((str(entry.get("timestamp", "")) for entry in all_records), default="Never"),
    }


def daily_usage(records: Iterable[dict[str, Any]]) -> list[dict[str, Any]]:
    """Group successful runs by UTC calendar date, oldest first.

    >>> daily_usage([{"status": "success", "timestamp": "2026-12-01T13:00:00+00:00",
    ...               "files_moved": 2, "elapsed_seconds": 0,
    ...               "manual_seconds_per_file": 30}])[0]["minutes_saved"]
    1.0
    """
    grouped: dict[str, dict[str, Any]] = defaultdict(
        lambda: {"runs": 0, "files_moved": 0, "seconds_saved": 0.0}
    )
    for entry in records:
        if entry.get("status") != "success":
            continue
        timestamp = str(entry.get("timestamp", ""))
        try:
            day = datetime.fromisoformat(timestamp.replace("Z", "+00:00")).date().isoformat()
        except ValueError:
            continue
        group = grouped[day]
        moved = max(0, int(entry.get("files_moved", 0)))
        group["runs"] += 1
        group["files_moved"] += moved
        group["seconds_saved"] += estimate_saved_seconds(
            moved,
            max(0, float(entry.get("elapsed_seconds", 0))),
            max(0, float(entry.get("manual_seconds_per_file", 40))),
        )
    return [
        {
            "date": day,
            "runs": data["runs"],
            "files_moved": data["files_moved"],
            "minutes_saved": round(data["seconds_saved"] / 60, 2),
        }
        for day, data in sorted(grouped.items())
    ]
