# SEC XBRL Benford Monitor

## Design
1. Read the current and, if necessary, previous quarter's SEC xbrl.idx.
2. Select filings dated today or yesterday in US Eastern time; look up each company's SIC via SEC submissions API.
3. Find the extracted XBRL instance in the individual filing detail page. Extract finite numeric facts with contextRef and unitRef, including extensions. The SEC-extracted instance resolves inline scale and sign.
4. Exclude zero and use absolute first significant digits. Compare empirical cumulative proportions against log10(1+1/d). Calculate maximum absolute difference (KS) and simulate 9,999 multinomial samples with fixed seed to estimate a discrete-null p-value. Flag p < 0.05; fewer than 30 observations are insufficient (a chosen screening threshold, not a universal rule).
5. Append each new filing to results.csv, avoiding duplicate filing paths. Send an email listing newly flagged companies or stating no new violations, with errors and insufficient samples disclosed.
6. Schedule every four hours using Windows Task Scheduler.

## Windows setup
Open a terminal in this folder:

    python -m pip install -r requirements.txt
    Copy-Item .env.example .env
    notepad .env

Fill in your SEC contact identity and SMTP credentials. For Gmail use an app password if your account supports it, not your normal password. Other providers may require different authentication; this code supports SMTP over SSL. Never submit your filled .env or share its password.

    python -m doctest -v monitor.py
    python monitor.py --demo
    python monitor.py --live

Confirm the email arrives and review results.csv if qualifying filings exist. To install the schedule, run `powershell -ExecutionPolicy Bypass -File .\schedule.ps1` from this directory. Confirm the task in Task Scheduler and run it manually once. The computer must be awake and have internet access. To remove it: `Unregister-ScheduledTask -TaskName 'SEC Benford Monitor' -Confirm:$false`.

## Notebook and verification
Open Analysis.ipynb, restart kernel, and run all cells from the project folder. Saved outputs use synthetic examples, not SEC observations. The live SEC retrieval, SMTP delivery and Windows task registration have not been tested here. The full-index is updated through the previous business day; four-hour polling does not guarantee intraday data. Date-only index entries support calendar dates, not a precise rolling 24-hour window. A weekend or holiday may produce no matches. The code reports missing instance XML as an error; it does not silently substitute company-wide facts. It does not deduplicate repeated numeric tags across contexts, and uses all numeric facts, including ratios and counts; these can limit the suitability of Benford screening. A flag is not proof of fraud. Repeated tests across companies are not adjusted for multiple comparisons. The old Benford program was not provided; this is a fresh implementation.

## Sources
- https://www.sec.gov/search-filings/edgar-search-assistance/accessing-edgar-data
- https://www.sec.gov/search-filings/edgar-application-programming-interfaces
- https://www.sec.gov/Archives/edgar/full-index/
- https://www.sec.gov/data-research/structured-data/inline-xbrl
