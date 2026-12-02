"""Preview/install/remove a four-hour native OS schedule (Windows, macOS, Linux).

Nothing is installed without an explicit --install flag. Requires platform
scheduler permissions; core functionality needs no scheduler integration.
"""

from __future__ import annotations

import argparse
from pathlib import Path
import shlex
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
MARKER = "# study-file-organizer-automation"
WINDOWS_NAME = "StudyFileOrganizerPortable"


def unix_cron_line() -> str:
    """Generate a four-hour cron entry using absolute paths."""
    command = f"{shlex.quote(sys.executable)} {shlex.quote(str(ROOT / 'run_organizer.py'))} --once"
    return f"0 */4 * * * {command} {MARKER}"


def windows_action() -> str:
    """Quote Python and script paths for Windows Task Scheduler."""
    return subprocess.list2cmdline([sys.executable, str(ROOT / "run_organizer.py"), "--once"])


def manage_schedule(action: str) -> None:
    windows = sys.platform == "win32"
    if windows:
        cmd = ["schtasks", "/Create", "/F", "/SC", "HOURLY", "/MO", "4",
               "/TN", WINDOWS_NAME, "/TR", windows_action()]
        if action == "show":
            print("Windows Task Scheduler command (preview only):")
            print(subprocess.list2cmdline(cmd))
        elif action == "install":
            subprocess.run(cmd, check=True)
            print(f"Installed Windows scheduled task: {WINDOWS_NAME}")
        elif action == "remove":
            subprocess.run(["schtasks", "/Delete", "/F", "/TN", WINDOWS_NAME], check=True)
            print(f"Removed task: {WINDOWS_NAME}")
    else:
        line = unix_cron_line()
        if action == "show":
            print("cron entry (preview only):")
            print(line)
            return
        proc = subprocess.run(["crontab", "-l"], capture_output=True, text=True)
        if proc.returncode not in (0, 1):
            raise RuntimeError(proc.stderr.strip() or "Unable to read current crontab")
        old = proc.stdout if proc.returncode == 0 else ""
        kept = [row for row in old.splitlines() if MARKER not in row]
        if action == "install":
            kept.append(line)
        contents = "\n".join(kept) + "\n" if kept else ""
        subprocess.run(["crontab", "-"], input=contents, text=True, check=True)
        print("Installed cron schedule" if action == "install" else "Removed cron schedule")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--show", action="store_true", help="Preview only (default)")
    group.add_argument("--install", action="store_true", help="Install every-four-hours schedule")
    group.add_argument("--remove", action="store_true", help="Remove the schedule")
    args = parser.parse_args()
    manage_schedule("install" if args.install else "remove" if args.remove else "show")


if __name__ == "__main__":
    main()
