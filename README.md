# 📊 AI DevOps Log Analyzer

An AI-powered tool that reads server log files, detects issues, visualizes statistics with charts, explains problems using **Google Gemini**, and generates a downloadable **PDF report**.

Built to be simple, clean, and beginner-friendly — perfect for a 2-day college/portfolio project.

---

## 🧠 What This Project Does

1. You upload a `.log` or `.txt` file containing server logs.
2. The app scans every line and detects `INFO`, `WARNING`, `ERROR`, and `CRITICAL` entries.
3. It counts them and shows a dashboard with metric cards + bar chart + pie chart.
4. It sends the important logs (WARNING/ERROR/CRITICAL) to **Google Gemini**, which explains:
   - Root Cause
   - Severity
   - Suggested Fixes
   - Prevention Tips
5. It generates a professional **PDF report** you can download.

---

## 🗂️ Folder Structure

```
AI-DevOps-Log-Analyzer/
│
├── app.py                  # Main Streamlit application (entry point)
├── requirements.txt        # Python dependencies
├── Dockerfile               # Docker image definition
├── docker-compose.yml       # Docker Compose setup
├── .env.example              # Template for environment variables
├── README.md                 # This file
│
├── logs/
│   └── sample.log            # Example log file to test the app with
│
├── reports/                  # Generated PDF reports get saved/downloaded here
│
└── utils/
    ├── __init__.py
    ├── parser.py              # Reads & parses log files
    ├── analyzer.py             # Counts logs + calls Gemini API
    ├── charts.py                # Builds Plotly bar/pie charts
    └── report.py                 # Builds the downloadable PDF report
```

---

## ⚙️ Setup Instructions (Run Locally)

### 1. Clone / Download the project
```bash
cd AI-DevOps-Log-Analyzer
```

### 2. Create a virtual environment (recommended)
```bash
python -m venv venv
source venv/bin/activate   # On Windows: venv\Scripts\activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Set up your Gemini API Key
```bash
cp .env.example .env
```
Open `.env` and paste your key:
```
GEMINI_API_KEY=your_real_key_here
```
Get a free key here: https://aistudio.google.com/app/apikey

### 5. Run the app
```bash
streamlit run app.py
```

Open your browser at: **http://localhost:8501**

---

## 🐳 Run with Docker (Alternative)

```bash
docker compose up --build
```

Then open: **http://localhost:8501**

---

## 🧪 Testing the App

Use the included sample log file at `logs/sample.log` — just upload it in the app and click **Analyze Logs**.

---

## 📚 Full Beginner-Friendly Explanation

### 🔹 What is Streamlit?
Streamlit is a Python library that turns a regular Python script into a web app — with no HTML, CSS, or JavaScript required. Every time a user interacts with a widget (like clicking a button), Streamlit **reruns the entire script from top to bottom**. That's why we use `st.session_state` — a special dictionary-like object that persists data (like our parsed logs) across those reruns.

### 🔹 File-by-File Explanation

#### `app.py` (Main Application)
This is the file you run. It:
- Sets up the page (`st.set_page_config`) in wide mode with a sidebar.
- Shows a file uploader widget (`st.file_uploader`).
- When "Analyze Logs" is clicked, it calls our `utils` functions in order:
  `parse_log_file()` → `get_log_statistics()` → `analyze_logs_with_gemini()` → `generate_pdf_report()`.
- Displays everything using Streamlit widgets: `st.metric`, `st.plotly_chart`, `st.markdown`, `st.download_button`.
- Wraps risky operations (file reading, API calls) in `try/except` blocks so the app never crashes — it shows a friendly `st.error()` message instead.

#### `utils/parser.py`
- `parse_log_file(file_content)`: Splits the uploaded file into lines, and for each line uses a **regular expression** (`re.search`) to detect whether it contains the word INFO, WARNING, ERROR, or CRITICAL. It builds a list of dictionaries — one per recognized line.
- `validate_file_extension(filename)`: A simple check that the uploaded file ends in `.log` or `.txt`.

**Why regex?** Regular expressions let us search text for patterns. `\bERROR\b` means "find the exact word ERROR, not part of another word" — the `\b` is a "word boundary."

#### `utils/analyzer.py`
- `get_log_statistics(parsed_logs)`: Uses Python's `collections.Counter` — a special dictionary that automatically counts occurrences — to count how many logs of each level exist.
- `get_recent_error_logs(...)`: Filters and returns only the most recent ERROR/CRITICAL entries for the dashboard.
- `get_logs_for_ai_analysis(...)`: Filters out INFO logs, keeping only WARNING/ERROR/CRITICAL — these are the only ones worth sending to Gemini.
- `analyze_logs_with_gemini(...)`: This is the AI integration. It:
  1. Configures the `google-generativeai` client with your API key.
  2. Builds a prompt asking Gemini to return a structured Markdown explanation (Executive Summary, Root Cause, Severity, Fixes, Prevention).
  3. Calls `model.generate_content(prompt)` and returns Gemini's text response.
  4. Wraps errors in a clean `RuntimeError` so `app.py` can display a friendly message.

#### `utils/charts.py`
Uses **Plotly** (`plotly.graph_objects`) to build:
- A **bar chart** comparing counts of each log level.
- A **donut/pie chart** showing the percentage split.

Both charts use a consistent color scheme (blue=INFO, orange=WARNING, red=ERROR, purple=CRITICAL) so the dashboard feels cohesive.

#### `utils/report.py`
Uses **ReportLab** to build a PDF entirely in memory (using `BytesIO`, so no temporary files are needed on disk). It:
1. Creates styled paragraphs for the title, date, and section headings.
2. Builds a statistics **table** using `reportlab.platypus.Table`.
3. Converts Gemini's Markdown response (like `**bold**` and `## headings`) into ReportLab-compatible formatting.
4. Returns the finished PDF as bytes, which Streamlit's `st.download_button` serves directly to the browser.

### 🔹 How Gemini API Works (Simplified)
1. You send Gemini a **prompt** (a block of text describing what you want).
2. Gemini (a Large Language Model) reads it and generates a text response based on patterns learned from huge amounts of training data.
3. We ask it to follow a specific structure (Executive Summary, Root Cause, etc.) so the output is predictable and easy to display/format.
4. The `google-generativeai` Python SDK handles all the HTTP requests behind the scenes — we just call `model.generate_content(prompt)`.

### 🔹 How Docker Works (Simplified)
- **Dockerfile**: A recipe for building a self-contained environment (a "container image") that has Python, our dependencies, and our code all bundled together — so the app runs identically on any machine.
- **docker-compose.yml**: A config file that says "build this Dockerfile, expose port 8501, and load environment variables from `.env`." Running `docker compose up --build` builds the image and starts the container in one command.
- This means anyone can run your project with **zero manual setup** — no need to install Python or dependencies locally.

### 🔹 Complete Execution Flow
```
User uploads file
      ↓
Click "Analyze Logs"
      ↓
parser.py → reads & tags each line (INFO/WARNING/ERROR/CRITICAL)
      ↓
analyzer.py → counts logs (Counter) + filters WARNING/ERROR/CRITICAL
      ↓
analyzer.py → sends filtered logs to Gemini API → gets AI explanation
      ↓
charts.py → builds bar chart + pie chart from counts
      ↓
app.py → displays metric cards, charts, recent errors, AI analysis
      ↓
report.py → builds PDF combining stats + AI analysis
      ↓
User clicks "Download PDF Report"
```

---

## 🎤 How to Explain This Project in Interviews

**Elevator pitch:**
> "I built an AI-powered DevOps tool that parses server log files, classifies log severity using regex, visualizes the results with interactive charts, and uses Google's Gemini LLM to automatically generate root-cause analysis and fix recommendations — all packaged as a downloadable PDF report and containerized with Docker."

**Key talking points:**
- **Problem it solves**: DevOps engineers spend a lot of time manually reading logs to figure out what went wrong. This tool automates the first-pass triage using AI.
- **Regex parsing**: Explain how `re.search` with word boundaries (`\b`) reliably classifies each log line without needing a complex parser.
- **Separation of concerns**: Each file in `utils/` has a single responsibility (parsing, analysis, charts, reporting) — this is a clean, testable architecture.
- **Prompt engineering**: You designed a structured prompt so Gemini's output is consistent and easy to parse into a report.
- **State management in Streamlit**: Explain `st.session_state` and why it's needed given Streamlit's "rerun on every interaction" model.
- **Error handling**: Walk through the 5 handled failure cases (no file, wrong type, empty file, missing API key, Gemini API error) — shows you think about production-readiness, not just the happy path.
- **Docker**: Shows you understand deployment and environment reproducibility, not just writing code that "works on my machine."
- **Future extensibility**: Mention that the architecture is ready for AWS S3 integration (e.g., storing uploaded logs and generated reports in a bucket) without needing to restructure the code.

---

## 🚀 Future Improvements (Not Implemented Yet)
- Store uploaded logs and generated PDF reports in **AWS S3**.
- Support multiple file uploads / historical comparisons.
- Add log-level filtering in the dashboard.
- Add authentication for multi-user usage.

---

## 📦 Tech Stack Summary

| Layer          | Technology              |
|----------------|--------------------------|
| Frontend/UI    | Streamlit                |
| AI             | Google Gemini API        |
| Log Parsing    | Python `re`, `collections.Counter` |
| Charts         | Plotly                   |
| PDF Generation | ReportLab                |
| Config         | python-dotenv            |
| Containerization | Docker, Docker Compose |

---

Built as a beginner-friendly, portfolio-ready AI + DevOps project. 🎓
