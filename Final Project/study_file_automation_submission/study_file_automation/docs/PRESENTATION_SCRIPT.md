# 10-minute in-person presentation — speaking script

**Project:** Study File Organizer — Python automation, usage logs, and Streamlit dashboard  
**Audience:** programming instructor / classmates  
**Length:** 10:00 total with the slide-by-slide timing below.  
**Important:** The 40-second/file, three-times/week baseline is **illustrative**. Before presenting it as your own actual routine, time yourself organizing 13 files manually and adjust the numbers. This script transparently calls the figures estimates.

## Slide 1 — Why I built this (0:35)

“Today I’m showing a Python project called Study File Organizer. The goal is to automate a repetitive student or IT task: sorting downloads, assignments, notebooks, images, and other files into organized folders. Instead of moving every file manually, one script recognizes file types, moves them safely, and records what happened. I also built a second program that measures usage, and a Streamlit dashboard that shows how frequently the tool runs and how much time it may save. Everything works with sample data and without private accounts.”

## Slide 2 — The task before automation (0:55)

“Without automation, the workflow is repetitive. First I inspect the new files. Then I decide whether each belongs with code, documents, data, pictures or other materials. Next I find or create the correct folder, then drag and drop the file. The same process repeats whenever another assignment or project produces more files. This is not technically difficult, but it is easy to forget and the files can pile up. I wanted a safe system that works even when I’m not actively using the computer. The program processes only the top level of an inbox so it does not unexpectedly reorganize whole folders.”

## Slide 3 — Time and frequency baseline (0:55)

“To evaluate whether automation is useful, I defined a test baseline. There are thirteen synthetic files in this project, and I assumed forty seconds of manual handling time for each file. Thirteen times forty is five hundred twenty seconds, or eight minutes and forty seconds per cleanup session. At an illustrative frequency of three sessions a week, that is about twenty-six minutes weekly, or six and a half hours during a fifteen-week semester. These are assumptions, not stopwatch measurements of my own history. To improve accuracy, I would time a real manual cleanup and replace the forty-second number.”

## Slide 4 — Project design (1:00)

“The design separates responsibilities instead of putting everything into one big script. The organizer entry point is run_organizer.py. It calls a reusable Python library in a package named study_organizer. The core module classifies files, picks safe destinations, and moves them. A usage module writes structured log events. The independent usage_tracker.py program reads that log and summarizes usage frequency. Streamlit reads the same data to display metrics and charts. Finally, either a repeating scheduler or an operating-system scheduled task starts the first program automatically. This design keeps the core logic reusable and the dashboard independent from the file-moving operation.”

## Slide 5 — Reusable Python functions (1:05)

“The assignment requires at least four library functions; my project includes eight public functions. For example, categorize_file maps an extension like dot-p-y or dot-p-d-f to the right folder. unique_destination checks for existing files, so two files called notes.txt do not overwrite each other. organize_files performs the move or previews it first. estimate_saved_seconds calculates the manual-time estimate minus measured program runtime. I also made functions that append a log record, load records, summarize totals, and group the totals by day. I documented inputs and outputs and embedded doctests in the library itself. The functions use Python’s pathlib module, so they work with Windows and other operating-system paths.”

## Slide 6 — Unattended automation (1:00)

“Automation is not just pushing a button once. I included two ways to keep this running. The recommended option uses Windows Task Scheduler or cron on macOS and Linux. There is an installer that can preview the planned command before a user chooses to install the task. It schedules the organizer about every four hours, without needing someone to manually open the script each time. For classroom demonstration, there is also a scheduler.py program that runs in a loop at a chosen interval. The important limitation is that a loop must remain running, while a native scheduled task depends on the computer being on and able to execute it. I never installed a task on someone else’s machine during development.”

## Slide 7 — Second program and usage logs (0:50)

“The second program, usage_tracker.py, answers the question ‘How much was this library used?’ Every execution appends a JSONL record with its timestamp, status, number of files moved, duration, and assumed manual time per file. The tracker sums successful runs and counts files moved. It excludes dry-run previews and errors from time-saving totals, because they did not actually organize any files. Storing run events rather than just a single total also gives us a history that the dashboard can graph. It can be inspected with a text editor or summarized from the command line.”

## Slide 8 — Streamlit dashboard (1:00)

“The Streamlit app makes the logs understandable at a glance. The top indicators show the number of successful executions, the number of files organized, the estimated time saved, and failed runs. It also compares estimated manual sorting time with actual script runtime. Charts show executions per day and estimated minutes saved per day. For the actual thirteen-file test run, the estimate is approximately eight point six seven minutes. The computer processed those files in only a few milliseconds, but that does not prove I saved eight minutes in real life—the savings depend on the manual assumption. I also provided clearly labeled synthetic historical data to demonstrate trends without inventing real usage history.”

## Slide 9 — Testing and portability (0:55)

“One major requirement was that the whole project works on another computer. I used paths relative to the project instead of writing a personal folder path directly into the code. There is a requirements.txt file, an installable package definition, a README, a folder of synthetic example files, and isolated tests. The tests create temporary folders rather than touching someone’s actual downloads. In this environment, sixteen unit and integration tests passed, along with fifteen embedded doctest examples. The integration test even starts the real command-line program in a subprocess. The dashboard needs Streamlit and pandas, but the core logic and tests work using the Python standard library.”

## Slide 10 — Challenges and AI evaluation (1:10)

“The first challenge was avoiding data loss. If I simply moved a file to an existing name, it could overwrite it. I fixed that with automatic numbered names and a test that checks the original file stays unchanged. Another challenge was honest measurement: a dry run should not create fake time-savings statistics, so previews and errors are separated from successful runs. I also ran into an actual doctest failure: writing a sample text file unexpectedly printed the character count. I corrected that test and ran the suite again. I used an AI assistant for initial code structure, boilerplate, testing ideas, and the documentation. That was useful for speed, but it did not replace checking the generated code. I still needed to test edge cases, review the safety of automatic file moves, and make sure the time-savings explanation was accurate.”

## Slide 11 — Live demonstration and conclusion (0:35)

“For a short demo, I can copy in the sample files, preview the moves, run the organizer once, and open the tracker and Streamlit dashboard. The expected result is thirteen organized files, one successful run, and an estimated savings value based on forty seconds per file. The project covers automation, a reusable documented Python library, doctests, a separate logger/tracker, Streamlit reporting, and portability. The next improvements I would add are undo support and more accurate timing from real use. Thanks.”

---

## Demo commands to keep in the terminal

Open the **project root** as your working directory and activate your Python environment.

```bash
python setup_demo.py
python run_organizer.py --dry-run
python run_organizer.py --once
python usage_tracker.py
python -m streamlit run dashboard.py
```

For the dashboard’s multi-day chart, enable **Use packaged demo data (synthetic)** in the sidebar, and explicitly say those previous runs were generated for demonstration only.

## If someone asks a question

**Did you measure manual time?** “Not yet; forty seconds per file is the documented illustrative assumption. The time comparison supports substituting a measured baseline.”

**Does it overwrite old documents?** “No. If a destination exists it adds a numbered suffix. I wrote a unit test for that behavior.”

**How does it run automatically?** “A native Task Scheduler or cron job triggers the same command every four hours after installation. A self-contained scheduler loop is included for demonstrations.”

**Can it work on another computer?** “Yes, with Python 3.10 or newer, install the listed dependencies, then run the packaged sample data and tests. Nothing requires my computer or account.”

**How was AI used?** “It sped up drafting and suggested tests, but I validated the output, fixed an actual failing doctest, and reviewed file safety and metrics.”
