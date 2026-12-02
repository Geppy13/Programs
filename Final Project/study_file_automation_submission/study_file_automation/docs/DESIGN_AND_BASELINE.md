# Design decisions, baseline and evaluation

## Problem and frequency

In college IT/programming work, downloaded lectures, code, notebooks, images, spreadsheets, and slides can accumulate in a single folder. The manual workflow is to inspect a filename, decide the right category, create/find that category folder, and move the file. This is repetitive and easy to forget.

**Classroom illustrative baseline (not independently measured):**

| Item | Assumption / result |
|---|---:|
| Example files in a cleanup session | 13 |
| Assumed manual handling time per file | 40 seconds |
| Assumed cleanup frequency | 3 times each week |
| Manual work per session | 8 minutes 40 seconds |
| Manual work per week | 26 minutes |
| Manual work per 15-week semester | 390 minutes (6.5 hours) |

This is an example model, not a claim about the presenter's personal behavior. Before the live presentation, measure your actual 13-file manual sorting time and replace the estimates. The dashboard records actual program duration and derives estimated net savings using each run's configurable manual baseline.

## Goals

1. Make the repeating task fully unattended after schedule installation.
2. Protect existing files against overwriting.
3. Record real executions separately from previews and errors.
4. Support a tester running the same program on a different computer.
5. Show usage and estimated time saved visually without needing personal credentials.

## Architecture / data movement

```text
Synthetic sample input or user-owned inbox
                  |
                  v
        run_organizer.py <--- native OS scheduler / scheduler.py
                  |
                  v
         study_organizer/core.py
             |        |
             |        +--> classify and choose unused destination
             +------------> move files by category
                  |
                  v
         study_organizer/usage.py
                  |
                  v
       workspace/logs/usage.jsonl
              /          \
             v            v
   usage_tracker.py     dashboard.py (Streamlit)
   terminal report      KPIs, trend charts, history
```

The first executable calls the library and writes one structured record per invocation. The second executable independently reads and summarizes these events. Streamlit reads the same log; it does not need to modify the inbox.

## Design tradeoffs and challenges

- **Collision safety:** Dropping files into the same folder risks overwriting `notes.txt`. Fixed with `unique_destination()` and numbered suffixes; unit tests verify the old file's content survives.
- **Reliable metrics:** Counting preview runs as time saved would inflate the results. Fixed by logging `preview` and `success` separately and excluding previews/failures from saved-time calculations.
- **Testing across computers:** `C:\Users\...` or `/home/student/...` would break on another machine. Fixed by relative project defaults resolved from `__file__`, cross-platform `pathlib`, CLI path overrides, temporary test folders and packaged sample inputs.
- **Unattended execution:** A Python `while` loop stops when the computer turns off. Provided two solutions: a loop for quick demonstration and a native Task Scheduler/cron installer for durable recurring execution.
- **Privacy:** Real account integrations would require sharing credentials. Chose an offline workflow with synthetic data and no external services.
- **Interpretation:** Number of files × seconds per file is an estimate. Exposed the assumption, subtracted actual runtime, and documented the need to perform a manual stopwatch test.

## Validation performed in the development environment

- Embedded doctests: **15 examples passed** (8 in `core.py`, 7 in `usage.py`).
- Automated unit/integration tests: **16 passed**.
- Integration test ran the real `run_organizer.py` subprocess in a temporary workspace.
- An additional real sample demonstration previewed and moved **13 synthetic files**, leaving a usable usage log.
- Native task installation was not performed on a user device, but the OS-specific command-preview path was tested.
- Syntax validation does not replace opening the dashboard in a browser with installed dependencies.

## AI assistant / Copilot evaluation

An AI assistant was used to generate an initial module structure, tests, CLI commands, documentation and presentation outline. Its usefulness was greatest for boilerplate and suggesting edge cases quickly. The resulting code still required verification: the initial doctest printed the return value from `Path.write_text` and failed. That example was corrected and the doctests then passed. The duplicate-file and dry-run cases were checked with independent tests. Another limitation is that generated scheduling commands must be verified against the actual operating system before relying on them.

**Evaluation:** AI accelerated drafting, but code should not be accepted without reading it, testing it with isolated paths, checking safety conditions, and validating the time-savings interpretation. The presenter should explain which steps they personally inspected and executed.

## Future improvement ideas

File-content detection, a reversible move-history/undo command, notifications after runs, secure rotation of logs, user-adjustable categories, and scheduler-status reporting within the dashboard.
