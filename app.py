"""
app.py
------
This is the MAIN entry point of the AI DevOps Log Analyzer.
Run it with:  streamlit run app.py

It ties together all the pieces:
    1. utils/parser.py    -> reads & parses the uploaded log file
    2. utils/analyzer.py  -> counts logs + calls Gemini for AI analysis
    3. utils/charts.py    -> builds Plotly bar/pie charts
    4. utils/report.py    -> builds a downloadable PDF report
"""

import os
from datetime import datetime

import streamlit as st
from dotenv import load_dotenv

from utils.parser import parse_log_file, validate_file_extension
from utils.analyzer import (
    get_log_statistics,
    get_recent_error_logs,
    get_logs_for_ai_analysis,
    analyze_logs_with_gemini,
)
from utils.charts import create_bar_chart, create_pie_chart
from utils.report import generate_pdf_report


# --------------------------------------------------------------------------
# 1. APP CONFIGURATION
# --------------------------------------------------------------------------

# Load environment variables (like GEMINI_API_KEY) from the .env file.
load_dotenv()

st.set_page_config(
    page_title="AI DevOps Log Analyzer",
    page_icon="📊",
    layout="wide",          # "Wide mode" as requested.
    initial_sidebar_state="expanded",
)

# We use Streamlit's "session_state" to remember data between reruns
# (Streamlit reruns the whole script on every interaction, so we need
# this to avoid losing our parsed logs / analysis every time).
if "parsed_logs" not in st.session_state:
    st.session_state.parsed_logs = None
if "stats" not in st.session_state:
    st.session_state.stats = None
if "gemini_analysis" not in st.session_state:
    st.session_state.gemini_analysis = None
if "uploaded_filename" not in st.session_state:
    st.session_state.uploaded_filename = None


# --------------------------------------------------------------------------
# 2. SIDEBAR
# --------------------------------------------------------------------------

with st.sidebar:
    st.title("📊 AI DevOps Log Analyzer")
    st.markdown(
        "An AI-powered tool that analyzes DevOps server logs, "
        "visualizes statistics, and generates smart explanations "
        "using **Google Gemini**."
    )

    st.markdown("---")
    st.subheader("⚙️ Status")

    api_key = os.getenv("GEMINI_API_KEY")
    if api_key:
        st.success("Gemini API Key: Loaded ✅")
    else:
        st.error("Gemini API Key: Missing ❌")
        st.caption("Add GEMINI_API_KEY to your .env file (see .env.example).")

    st.markdown("---")
    st.subheader("📌 How it works")
    st.markdown(
        """
        1. Upload a `.log` or `.txt` file
        2. Click **Analyze Logs**
        3. View statistics & charts
        4. Read the AI-generated explanation
        5. Download the PDF report
        """
    )

    st.markdown("---")
    st.caption("Built with Python, Streamlit, Gemini, Plotly & ReportLab.")


# --------------------------------------------------------------------------
# 3. HOME PAGE - HEADER
# --------------------------------------------------------------------------

st.title("📊 AI DevOps Log Analyzer")
st.markdown(
    "Upload a server log file to automatically detect **INFO**, **WARNING**, "
    "**ERROR** and **CRITICAL** events, visualize statistics, and get an "
    "AI-powered root cause analysis with suggested fixes."
)

st.markdown("---")


# --------------------------------------------------------------------------
# 4. FILE UPLOAD
# --------------------------------------------------------------------------

st.subheader("1️⃣ Upload Log File")

uploaded_file = st.file_uploader(
    "Choose a .log or .txt file",
    type=["log", "txt"],
    help="Upload a server log file containing INFO/WARNING/ERROR/CRITICAL entries.",
)

col1, col2 = st.columns([1, 5])
with col1:
    analyze_clicked = st.button("🔍 Analyze Logs", type="primary", use_container_width=True)


# --------------------------------------------------------------------------
# 5. HANDLE "ANALYZE LOGS" BUTTON CLICK
# --------------------------------------------------------------------------

if analyze_clicked:

    # ---- Error Handling: No file uploaded ----
    if uploaded_file is None:
        st.error("⚠️ Please upload a .log or .txt file before analyzing.")

    # ---- Error Handling: Wrong file type (extra safety check) ----
    elif not validate_file_extension(uploaded_file.name):
        st.error("⚠️ Invalid file type. Please upload a .log or .txt file.")

    else:
        # Read the raw file content as text.
        raw_bytes = uploaded_file.read()
        try:
            file_content = raw_bytes.decode("utf-8")
        except UnicodeDecodeError:
            file_content = raw_bytes.decode("latin-1")  # fallback for odd encodings

        # ---- Error Handling: Empty file ----
        if not file_content.strip():
            st.error("⚠️ The uploaded file is empty. Please upload a valid log file.")
        else:
            # Parse the log file into structured entries.
            parsed_logs = parse_log_file(file_content)

            if not parsed_logs:
                st.warning(
                    "No recognizable log entries (INFO/WARNING/ERROR/CRITICAL) "
                    "were found in this file."
                )
            else:
                # Save results into session_state so they persist across reruns.
                st.session_state.parsed_logs = parsed_logs
                st.session_state.stats = get_log_statistics(parsed_logs)
                st.session_state.uploaded_filename = uploaded_file.name

                # ---- Error Handling: Missing Gemini API Key ----
                if not api_key:
                    st.error(
                        "⚠️ Missing Gemini API Key. Statistics and charts will "
                        "still work, but AI analysis is disabled. Please add "
                        "GEMINI_API_KEY to your .env file."
                    )
                    st.session_state.gemini_analysis = None
                else:
                    logs_for_ai = get_logs_for_ai_analysis(parsed_logs)
                    with st.spinner("🤖 Gemini is analyzing your logs..."):
                        try:
                            analysis = analyze_logs_with_gemini(logs_for_ai, api_key)
                            st.session_state.gemini_analysis = analysis
                        # ---- Error Handling: Gemini API error ----
                        except (ValueError, RuntimeError) as e:
                            st.error(f"⚠️ {str(e)}")
                            st.session_state.gemini_analysis = None

                st.success("✅ Log analysis complete!")


st.markdown("---")


# --------------------------------------------------------------------------
# 6. DASHBOARD (only shown after logs have been analyzed)
# --------------------------------------------------------------------------

if st.session_state.parsed_logs is not None and st.session_state.stats is not None:

    stats = st.session_state.stats
    parsed_logs = st.session_state.parsed_logs

    st.subheader("2️⃣ Dashboard")

    # ---- Metric Cards ----
    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric("Total Logs", stats["total"])
    m2.metric("INFO", stats["INFO"])
    m3.metric("WARNING", stats["WARNING"])
    m4.metric("ERROR", stats["ERROR"])
    m5.metric("CRITICAL", stats["CRITICAL"])

    st.markdown("")

    # ---- Charts ----
    chart_col1, chart_col2 = st.columns(2)
    with chart_col1:
        st.plotly_chart(create_bar_chart(stats), use_container_width=True)
    with chart_col2:
        st.plotly_chart(create_pie_chart(stats), use_container_width=True)

    # ---- Recent ERROR Logs ----
    st.subheader("🚨 Recent ERROR / CRITICAL Logs")
    recent_errors = get_recent_error_logs(parsed_logs, limit=10)

    if recent_errors:
        for log in reversed(recent_errors):
            icon = "🟣" if log["level"] == "CRITICAL" else "🔴"
            st.markdown(f"{icon} **[{log['level']}]** {log['message']}")
    else:
        st.info("No ERROR or CRITICAL logs found. Your system looks healthy! ✅")

    st.markdown("---")

    # ----------------------------------------------------------------------
    # 7. GEMINI AI ANALYSIS SECTION
    # ----------------------------------------------------------------------

    st.subheader("3️⃣ AI Analysis (Google Gemini)")

    if st.session_state.gemini_analysis:
        st.markdown(st.session_state.gemini_analysis)
    else:
        st.info(
            "AI analysis is not available. This could be because no "
            "WARNING/ERROR/CRITICAL logs were found, or the Gemini API "
            "key is missing/invalid."
        )

    st.markdown("---")

    # ----------------------------------------------------------------------
    # 8. PDF REPORT DOWNLOAD
    # ----------------------------------------------------------------------

    st.subheader("4️⃣ Download Report")

    if st.session_state.gemini_analysis:
        pdf_buffer = generate_pdf_report(
            stats=stats,
            gemini_analysis=st.session_state.gemini_analysis,
            filename=st.session_state.uploaded_filename or "server.log",
        )

        st.download_button(
            label="📄 Download PDF Report",
            data=pdf_buffer,
            file_name=f"Analysis_Report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
            mime="application/pdf",
            type="primary",
        )
    else:
        st.warning(
            "⚠️ PDF report requires a completed AI analysis. "
            "Please make sure your Gemini API key is set and try again."
        )

else:
    st.info("👆 Upload a log file and click **Analyze Logs** to get started.")
