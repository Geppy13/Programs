"""Streamlit dashboard for run frequency and estimated study-file time savings."""

from __future__ import annotations

from pathlib import Path
import pandas as pd
import streamlit as st

from study_organizer.usage import daily_usage, load_records, summarize

ROOT = Path(__file__).resolve().parent
DEFAULT_LOG = ROOT / "workspace" / "logs" / "usage.jsonl"

st.set_page_config(page_title="Study Organizer Dashboard", page_icon="📚", layout="wide")
st.title("📚 Study File Organizer")
st.caption("Automated folder organization • Usage and estimated time savings")

st.sidebar.header("Data source")
log_string = st.sidebar.text_input("Usage log (JSONL)", value=str(DEFAULT_LOG),
                                   help="Default is portable: project/workspace/logs/usage.jsonl")
use_demo = st.sidebar.checkbox("Use packaged demo data (synthetic)", value=False)
if use_demo:
    log_string = str(ROOT / "samples" / "demo_usage.jsonl")
    st.warning("Showing clearly labeled SYNTHETIC sample history, not actual past use.")
st.sidebar.info("Savings are estimates based on the manual seconds/file recorded for each run.")

try:
    records = load_records(Path(log_string))
    summary = summarize(records)
    days = daily_usage(records)
except (OSError, ValueError, TypeError) as exc:
    st.error(f"Cannot read usage log: {exc}")
    st.stop()

col1, col2, col3, col4 = st.columns(4)
col1.metric("Successful runs", f"{summary['successful_runs']:,}")
col2.metric("Files organized", f"{summary['files_moved']:,}")
col3.metric("Estimated time saved", f"{summary['seconds_saved']/60:,.2f} min")
col4.metric("Failed runs", f"{summary['failed_runs']:,}")

st.markdown("### Time comparison")
left, right = st.columns(2)
left.metric("Estimated manual sorting", f"{summary['manual_seconds_estimated']/60:.2f} min")
right.metric("Actual automation runtime", f"{summary['automated_seconds']/60:.2f} min")

st.markdown("### Usage by date (UTC)")
if days:
    frame = pd.DataFrame(days)
    frame["date"] = pd.to_datetime(frame["date"])
    frame = frame.set_index("date")
    left, right = st.columns(2)
    with left:
        st.subheader("Library executions")
        st.bar_chart(frame[["runs"]])
    with right:
        st.subheader("Time saved (minutes)")
        st.line_chart(frame[["minutes_saved"]])
    st.subheader("Daily results")
    st.dataframe(frame, use_container_width=True)
else:
    st.info("No completed runs yet. Use `python setup_demo.py` then `python run_organizer.py --once`.")

with st.expander("Run history"):
    if records:
        history = pd.DataFrame([
            {
                "UTC timestamp": entry.get("timestamp", ""),
                "Status": entry.get("status", ""),
                "Files moved": entry.get("files_moved", 0),
                "Previews": entry.get("files_previewed", 0),
                "Runtime (s)": entry.get("elapsed_seconds", 0),
                "Estimated saved (min)": round(float(entry.get("seconds_saved", 0)) / 60, 2),
            }
            for entry in reversed(records)
        ])
        st.dataframe(history, use_container_width=True, hide_index=True)
    else:
        st.write("No records recorded yet.")

st.caption("Important: manual sorting time is an illustrative baseline, not a scientifically observed measurement. "
           "The file organizer leaves existing destination files intact and does not delete content.")
