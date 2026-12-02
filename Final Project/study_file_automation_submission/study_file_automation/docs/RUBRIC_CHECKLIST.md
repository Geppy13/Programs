# Assignment rubric — where to find everything

| Requirement | Where it is demonstrated |
|---|---|
| 1. Document manual time + frequency | `docs/DESIGN_AND_BASELINE.md` and README baseline: 13 files × *assumed* 40 sec = 8m40s, *assumed* three times/week. Replace assumptions with measured personal timing before claiming actual savings. |
| 2. Python library (at least 4 functions), doctests and docs | `study_organizer/core.py`, `study_organizer/usage.py` (8 public functions), `docs/API.md`, `python -m doctest -v ...` |
| 3. Unattended execution | `scheduler.py` recurring autonomous loop; `install_schedule.py --install` installs a native four-hour OS task after explicit setup |
| 4. Second program tracking frequency with logs | `usage_tracker.py` plus append-only events from `run_organizer.py` / `study_organizer/usage.py` |
| 5. Streamlit dashboard for use and savings | `dashboard.py`: executions, file totals, estimated saved time, run history and daily charts |
| 6. Portable, independently testable project | `requirements.txt`, `pyproject.toml`, `README.md`, `samples/inbox`, `samples/demo_usage.jsonl`, `tests/*`, relative paths; no credentials |
| 10-minute in-person presentation | `Study_File_Automation_Presentation.pptx` (11 slides with speaker notes) and `docs/PRESENTATION_SCRIPT.md` (total 10:00), AI effectiveness in slides 9–10 |

## Verification status

- Automated unit + integration tests: **16 passed**.
- Doctests: **15 examples passed**.
- Local integration: organizer successfully moved **13 example files** after a non-destructive dry run.
- Recurring scheduler: ran **2 automatic iterations** separated by a short interval in the test environment.
- OS scheduler: install command preview verified, **not installed** on a user computer.
- Dashboard code: syntax checked and chart/analytics path sanity-checked; full interactive browser launch requires installing Streamlit via `requirements.txt` on a machine with package access.

The original data in `samples/demo_usage.jsonl` is a **synthetic demonstration**, not user history. The demo baseline is an **assumption**, not a recorded manual stopwatch measurement.
