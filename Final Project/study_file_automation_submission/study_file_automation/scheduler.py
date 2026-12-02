"""Self-contained recurring automation when you want a long-running process.

For a persistent OS-managed schedule, see install_schedule.py.
"""

from __future__ import annotations

import argparse
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parent


def run_scheduler(interval_seconds: float, max_runs: int | None = None) -> int:
    """Run once now and then repeatedly after the specified interval.

    ``max_runs`` is intended for demos/tests. Otherwise this runs until
    stopped; it requires the process to remain running.
    """
    if interval_seconds <= 0:
        raise ValueError("interval_seconds must be positive")
    if max_runs is not None and max_runs < 1:
        raise ValueError("max_runs must be positive")
    runs = 0
    while max_runs is None or runs < max_runs:
        print(f"Starting automatic run #{runs + 1}", flush=True)
        subprocess.run([sys.executable, str(ROOT / "run_organizer.py"), "--once"], check=True)
        runs += 1
        if max_runs is None or runs < max_runs:
            print(f"Next run in {interval_seconds:g} seconds", flush=True)
            time.sleep(interval_seconds)
    return runs


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--interval-minutes", type=float, default=240,
                        help="Default is 240 minutes (4 hours)")
    parser.add_argument("--interval-seconds", type=float, help="Short interval for testing")
    parser.add_argument("--max-runs", type=int, help="Stop after N runs (testing/demo only)")
    args = parser.parse_args()
    interval = args.interval_seconds if args.interval_seconds is not None else args.interval_minutes * 60
    run_scheduler(interval, args.max_runs)


if __name__ == "__main__":
    main()
