"""
analyzer.py
-----------
This file has two jobs:

1. STATISTICS  -> Count how many INFO / WARNING / ERROR / CRITICAL logs
   we found (using collections.Counter).

2. AI ANALYSIS -> Send the WARNING/ERROR/CRITICAL logs to Google Gemini
   and ask it to explain Root Cause, Severity, Suggested Fix and
   Prevention Tips in plain English.
"""

import os
from collections import Counter

from google import genai


def get_log_statistics(parsed_logs: list) -> dict:
    """
    Counts how many logs of each level exist.

    Parameters
    ----------
    parsed_logs : list[dict]
        Output of parser.parse_log_file()

    Returns
    -------
    dict
        {
            "total": 14,
            "INFO": 6,
            "WARNING": 3,
            "ERROR": 3,
            "CRITICAL": 2
        }
    """
    # Counter automatically counts how many times each level appears.
    levels = [log["level"] for log in parsed_logs]
    counts = Counter(levels)

    return {
        "total": len(parsed_logs),
        "INFO": counts.get("INFO", 0),
        "WARNING": counts.get("WARNING", 0),
        "ERROR": counts.get("ERROR", 0),
        "CRITICAL": counts.get("CRITICAL", 0),
    }


def get_recent_error_logs(parsed_logs: list, limit: int = 10) -> list:
    """
    Returns the most recent ERROR and CRITICAL logs (useful for the
    dashboard's "Recent ERROR Logs" section).

    Parameters
    ----------
    parsed_logs : list[dict]
    limit : int
        Maximum number of logs to return.

    Returns
    -------
    list[dict]
    """
    error_logs = [
        log for log in parsed_logs
        if log["level"] in ("ERROR", "CRITICAL")
    ]
    # Return the last `limit` entries (most recent ones in the file).
    return error_logs[-limit:]


def get_logs_for_ai_analysis(parsed_logs: list) -> list:
    """
    Filters out only WARNING, ERROR and CRITICAL logs.
    INFO logs are not important enough to send to Gemini, and this also
    keeps our API usage smaller and cheaper.
    """
    return [
        log for log in parsed_logs
        if log["level"] in ("WARNING", "ERROR", "CRITICAL")
    ]


def get_gemini_client(api_key: str) -> genai.Client:
    """
    Creates a Gemini API client using the provided API key.
    Raises a ValueError if the key is missing so the app can show a
    friendly error message instead of crashing.
    """
    if not api_key:
        raise ValueError(
            "Gemini API Key is missing. Please set GEMINI_API_KEY in your .env file."
        )
    return genai.Client(api_key=api_key)


def analyze_logs_with_gemini(logs_to_analyze: list, api_key: str) -> str:
    """
    Sends the important logs (WARNING/ERROR/CRITICAL) to Google Gemini
    and asks it to return a structured explanation.

    Parameters
    ----------
    logs_to_analyze : list[dict]
        Logs returned by get_logs_for_ai_analysis()
    api_key : str
        Gemini API key loaded from the .env file.

    Returns
    -------
    str
        Gemini's full text response (Markdown formatted).

    Raises
    ------
    ValueError
        If the API key is missing.
    RuntimeError
        If the Gemini API call fails for any reason.
    """

    if not logs_to_analyze:
        return "No WARNING, ERROR, or CRITICAL logs were found, so no AI analysis is needed. Your system looks healthy!"

    # Step 1: Create the Gemini client with our API key.
    client = get_gemini_client(api_key)

    # Step 2: Build a clean text block of all the logs we want analyzed.
    logs_text = "\n".join(
        f"[{log['level']}] {log['message']}" for log in logs_to_analyze
    )

    # Step 3: Write a clear prompt asking Gemini for a structured answer.
    prompt = f"""
You are a Senior DevOps Engineer helping a student understand server log issues.

Below are WARNING, ERROR, and CRITICAL log entries extracted from a server log file:

{logs_text}

Please analyze these logs and respond in the following structured Markdown format:

## Executive Summary
(A short 2-3 sentence overview of what is going wrong overall)

## Root Cause Analysis
(Explain the most likely root cause(s) of these issues, in simple terms)

## Severity Assessment
(Rate overall severity as Low / Medium / High / Critical, and explain why)

## Suggested Fixes
(Give clear, practical, step-by-step fixes)

## Prevention Tips
(How to prevent these issues from happening again in the future)

Keep the explanation beginner-friendly and practical, as if explaining to a computer science student learning DevOps.
"""

    # Step 4: Call the Gemini model and get the response.
    try:
        model_name = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")
        response = client.models.generate_content(
            model=model_name,
            contents=prompt,
        )

        if not response or not response.text:
            raise RuntimeError("Gemini returned an empty response.")

        return response.text

    except Exception as e:
        # We wrap any Gemini error into a clean RuntimeError so app.py
        # can catch it and show a friendly message to the user.
        raise RuntimeError(f"Gemini API Error: {str(e)}")
