"""
parser.py
---------
This file is responsible for READING a log file and PARSING each line
to figure out what type of log it is (INFO, WARNING, ERROR, CRITICAL).

We use Python's built-in "re" (regular expressions) module to search
for these keywords inside each line of the log file.
"""

import re

# These are the only log levels our app understands.
# Using a list keeps the code easy to extend later (e.g. add "DEBUG").
LOG_LEVELS = ["CRITICAL", "ERROR", "WARNING", "INFO"]


def parse_log_file(file_content: str):
    """
    Takes the raw text content of a log file (as a string) and returns
    a list of parsed log entries.

    Each parsed log entry is a dictionary that looks like:
        {
            "line_number": 3,
            "level": "ERROR",
            "message": "2024-01-15 09:15:30 ERROR Database Timeout"
        }

    Parameters
    ----------
    file_content : str
        The entire content of the uploaded .log/.txt file.

    Returns
    -------
    list[dict]
        A list of dictionaries, one for each recognized log line.
        Lines that don't match any known log level are simply skipped.
    """

    if not file_content or not file_content.strip():
        # Empty file check -> caller (app.py) will handle showing an error.
        return []

    parsed_logs = []

    # Split the file into individual lines so we can process one at a time.
    lines = file_content.splitlines()

    for index, line in enumerate(lines, start=1):
        line = line.strip()

        # Skip completely blank lines.
        if not line:
            continue

        # Try to find a log level keyword in this line.
        # We check CRITICAL before ERROR because "CRITICAL" is a stronger
        # match and we don't want partial confusion between levels.
        detected_level = None
        for level in LOG_LEVELS:
            # \b makes sure we match the WHOLE WORD (e.g. "ERROR", not "ERRORS")
            pattern = r"\b" + level + r"\b"
            if re.search(pattern, line, re.IGNORECASE):
                detected_level = level
                break  # Stop at the first (highest priority) match found.

        # Only keep lines where we actually recognized a log level.
        if detected_level:
            parsed_logs.append({
                "line_number": index,
                "level": detected_level,
                "message": line
            })

    return parsed_logs


def validate_file_extension(filename: str) -> bool:
    """
    Checks whether the uploaded file has a valid extension (.log or .txt).

    Parameters
    ----------
    filename : str
        Name of the uploaded file, e.g. "server.log"

    Returns
    -------
    bool
        True if the extension is allowed, False otherwise.
    """
    if not filename:
        return False

    allowed_extensions = (".log", ".txt")
    return filename.lower().endswith(allowed_extensions)
