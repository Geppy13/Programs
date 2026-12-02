"""SECOND PROGRAM: read usage logs and report invocation frequency/savings.

Can be run even when Streamlit is not installed:
    python usage_tracker.py
    python usage_tracker.py --json
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from study_organizer.usage import daily_usage, load_records, summarize

BASE_DIR = Path(__file__).resolve().parent


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--log", type=Path, default=BASE_DIR / "workspace" / "logs" / "usage.jsonl")
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON")
    args = parser.parse_args()

    records = load_records(args.log)
    summary = summarize(records)
    by_day = daily_usage(records)
    if args.json:
        print(json.dumps({"summary": summary, "daily_usage": by_day}, indent=2))
        return
    print("STUDY FILE ORGANIZER — USAGE TRACKER")
    print("=" * 43)
    print(f"Runs (successful):    {summary['successful_runs']}")
    print(f"Preview runs:         {summary['preview_runs']}")
    print(f"Failed runs:          {summary['failed_runs']}")
    print(f"Files moved:          {summary['files_moved']}")
    print(f"Estimated manual time:{summary['manual_seconds_estimated']/60:>8.2f} min")
    print(f"Computer runtime:     {summary['automated_seconds']/60:>8.2f} min")
    print(f"Estimated time saved: {summary['seconds_saved']/60:>8.2f} min")
    print(f"Most recent run:      {summary['last_run']}")
    print("\nBy day (UTC):")
    if not by_day:
        print("  No completed runs yet; try python setup_demo.py && python run_organizer.py")
    else:
        for day in by_day:
            print(f"  {day['date']} | runs={day['runs']} files={day['files_moved']} "
                  f"saved={day['minutes_saved']:.2f} min")
    print("\nNote: time savings are ESTIMATES based on manual seconds/file, not stopwatch data.")


if __name__ == "__main__":
    main()
