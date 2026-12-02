# Study File Organizer — portable automation project

**Purpose:** Automatically sort a messy college/IT file inbox into extension-based folders, record each scheduled use, and measure estimated manual time avoided in a Streamlit dashboard. The supplied sample data is entirely synthetic and requires **no login, email address, API key, internet connection, or personal files** to test the core library.

> **Baseline is an assumption, not an observed personal measurement.** For the classroom demo, use 40 seconds to manually recognize, choose a folder for, and move one file. There are 13 bundled example files, so estimated manual effort is 13 × 40 seconds = **520 seconds (8 min 40 sec)**. If repeated three times per week, that is **26 minutes per week** before subtracting automation runtime. Record your own timing before presenting it as your real baseline.

## What the project does

- Classifies individual files into `Documents`, `Code`, `Data`, `Images`, `Presentations`, `Archives`, or `Other`.
- Moves **only top-level files** from `workspace/inbox/` into `workspace/organized/<Category>/`. Hidden files, symbolic links, and subfolders are skipped. Source files are not opened or executed; content is never deleted.
- Preserves existing names when possible; duplicate names become `notes (1).txt`, `notes (2).txt`, and so on. **Existing destination files are never overwritten.**
- Writes one JSONL log record for each actual run, dry-run preview, or run error.
- Reports execution frequency, files moved, actual program runtime, estimated manual sorting time, and estimated net time saved.
- Can run repeatedly via `scheduler.py` or every four hours using `install_schedule.py` and the computer's native scheduler.

## Requirements

- Python **3.10+**, Windows / macOS / Linux.
- Only standard-library Python is required for classification, scheduling loop, CLI logs, and unit/doctests.
- For the dashboard: `streamlit` and `pandas`, supplied in `requirements.txt`.
- For installing the OS-native four-hour schedule: Task Scheduler on Windows or `cron` on macOS/Linux. Installation is **optional**, may require scheduler permission, and is never done automatically.

## Step-by-step installation (on any computer)

Open a terminal in the folder containing this `README.md`.

```bash
# 1. Create a local virtual environment
python -m venv .venv

# 2. Activate it:
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
# source .venv/bin/activate

# 3. Install dashboard dependencies + editable library package
python -m pip install -r requirements.txt

# 4. Add the 13 harmless sample files to the demo inbox
python setup_demo.py

# 5. Preview the effect without changing anything
python run_organizer.py --dry-run

# 6. Move the sample files into category folders and log the run
python run_organizer.py --once

# 7. See how often it was executed and its estimated savings
python usage_tracker.py

# 8. View metrics/charts in your web browser
python -m streamlit run dashboard.py
```

PowerShell tip: if activation is restricted, you can invoke `.venv\Scripts\python.exe` directly for each Python command; activation is optional. In macOS/Linux shells, activate with `source .venv/bin/activate` and then use the commands above.

### Re-run with sample files

`python setup_demo.py` safely adds sample files that are missing from the inbox, without overwriting existing items. Run it followed by `python run_organizer.py --once` to generate another logged usage event. If the destination file already exists, the organizer creates a numbered new filename.

### Explore a populated dashboard immediately (synthetic data)

A separate, clearly labeled **synthetic** example of several historical runs is included in `samples/demo_usage.jsonl`. In the Streamlit sidebar, check **Use packaged demo data (synthetic)**. Uncheck it to return to actual project logs. From the terminal:

```bash
python usage_tracker.py --log samples/demo_usage.jsonl
```

These sample runs are fabricated solely to demonstrate the chart layout and must not be presented as actual past use.

## Automate without human intervention

**Option A — native system scheduling (recommended for ongoing use):**

```bash
python install_schedule.py --show      # inspect the exact command; does NOT install
python install_schedule.py --install   # explicitly create a four-hour schedule
python install_schedule.py --remove    # remove it later
```

Windows uses `schtasks` with `HOURLY /MO 4`; macOS/Linux uses `cron` (`0 */4 * * *`). The scheduled task runs `run_organizer.py --once` automatically. It uses the Python executable and project paths from the computer *where it is installed*, not any hardcoded developer paths. The computer must be powered on, and the user must have scheduler access; scheduling while asleep is platform-dependent. On Windows, running the installer with the intended virtual environment's Python ensures the scheduled task uses the same interpreter. Schedule installation was **not performed in the submitted sandbox**; preview mode and the underlying executable were tested.

**Option B — self-contained scheduler (no scheduler permissions):**

```bash
python scheduler.py --interval-minutes 240
# classroom demo: two runs separated by 2 seconds
python scheduler.py --interval-seconds 2 --max-runs 2
```

The first run happens immediately and subsequent runs are automatic until the process is stopped. This approach works without native task-scheduler permissions but requires the terminal/process to stay running.

## Use your own files safely

Do **not** point the organizer at your full Downloads folder without first previewing it. Copy a few files into the provided workspace and test there. For a custom folder:

```bash
python run_organizer.py --inbox "/path/to/my/inbox" --output "/path/to/sorted" --log "/path/to/logs/usage.jsonl" --dry-run
python run_organizer.py --inbox "/path/to/my/inbox" --output "/path/to/sorted" --log "/path/to/logs/usage.jsonl" --once
```

The example `/path/to/...` is a placeholder, not an actual project dependency. Do not use two identical folder paths. Files matching a destination name are renamed, not overwritten. A dry-run checks the logic before any changes.

## Run all tests — no external accounts required

```bash
# Unit + integration tests, including an actual subprocess execution
python -m unittest discover -s tests -v

# Embedded documentation tests
python -m doctest -v study_organizer/core.py study_organizer/usage.py

# Check Python syntax
python -m compileall -q study_organizer run_organizer.py usage_tracker.py scheduler.py install_schedule.py dashboard.py
```

Unit and doctests require only the standard library and temporary folders. The Streamlit UI requires the installation above. These are portable tests: they do not rely on a specific college computer, user folder, or credentials.

## How savings are calculated

The configurable **manual baseline** defaults to 40 seconds per moved file. To make it more accurate, time yourself sorting a representative set of files and divide the elapsed time by the number of files.

```text
estimated manual seconds = files moved × assumed manual seconds per file
estimated seconds saved = max(0, estimated manual seconds − actual automated runtime)
```

Change the assumption when running:

```bash
python run_organizer.py --manual-seconds-per-file 25 --once
```

Each run stores its assumption so historical figures stay consistent. Because automated runtime may be only milliseconds, a 13-file sample produces approximately `8.67 min` of *estimated* savings. This isn't a measured claim of actual historical productivity.

## Project directory

```text
study_file_automation/
├── study_organizer/
│   ├── __init__.py                 # importable reusable library
│   ├── core.py                     # classification, collision handling, moving
│   └── usage.py                    # JSONL logs, savings, usage statistics
├── run_organizer.py                # first program: perform and log the task
├── usage_tracker.py                # SECOND program: report usage frequency
├── dashboard.py                    # Streamlit analytics
├── scheduler.py                    # autonomous repeat loop
├── install_schedule.py             # OS schedule preview/install/remove
├── setup_demo.py                   # prepare safe sample input files
├── samples/
│   ├── inbox/                      # 13 safe synthetic test files
│   └── demo_usage.jsonl            # clearly labeled synthetic history
├── workspace/
│   ├── inbox/                      # real runs: input files
│   ├── organized/                  # real runs: sorted files
│   └── logs/usage.jsonl            # real runs: append-only usage history
├── tests/
│   ├── test_core.py
│   ├── test_usage.py
│   └── test_integration.py
├── docs/
│   ├── DESIGN_AND_BASELINE.md
│   ├── API.md
│   └── PRESENTATION_SCRIPT.md
├── requirements.txt
├── pyproject.toml
└── README.md
```

## Limitations and ethics

- Category assignment is by **extension**, not file contents, so mislabeled files may go to the wrong category.
- Files are moved, not copied. You should keep a backup for important files and verify the dry-run first.
- Savings estimates are based on a manual-time assumption. They are not verified productivity measurements.
- Time grouping uses UTC, so a late-night local run may appear on the next calendar date.
- The log stores file names and full file destinations; avoid pointing it at folders containing private information if you plan to share logs.
- JSONL logging is fine for a single scheduled process. Simultaneous multi-process writes and partial failures are not yet transaction-safe.
- The native scheduler cannot run while a computer is off. Use appropriate OS wake or catch-up settings if needed.

**Presentation:** `Study_File_Automation_Presentation.pptx` (included in the ZIP and also provided as a separate download) and `docs/PRESENTATION_SCRIPT.md`.
