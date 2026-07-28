"""
report.py
---------
This file generates a downloadable PDF report using the ReportLab library.

The PDF includes:
    - Project Title
    - Date of generation
    - Log Statistics table
    - Gemini AI Analysis
    - Recommendations

ReportLab builds PDFs by creating a list of "flowables" (paragraphs,
tables, spacers, etc.) and then rendering them all into a PDF document.
"""

import re
from datetime import datetime
from io import BytesIO

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)


def _clean_markdown_for_pdf(text: str) -> str:
    """
    Gemini returns text with Markdown formatting (## headings, **bold**, etc).
    ReportLab's Paragraph understands a *limited* subset of HTML-like tags,
    so we convert the most common Markdown patterns into that format.
    """
    # Convert **bold** -> <b>bold</b>
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)

    # Convert ## Headings -> bold line (handled per-line below)
    lines = text.split("\n")
    cleaned_lines = []
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("## "):
            cleaned_lines.append(f"<b><font size=13>{stripped[3:]}</font></b>")
        elif stripped.startswith("# "):
            cleaned_lines.append(f"<b><font size=15>{stripped[2:]}</font></b>")
        elif stripped.startswith("- ") or stripped.startswith("* "):
            cleaned_lines.append(f"&bull; {stripped[2:]}")
        else:
            cleaned_lines.append(stripped)

    return "\n".join(cleaned_lines)


def generate_pdf_report(stats: dict, gemini_analysis: str, filename: str = "server.log") -> BytesIO:
    """
    Builds the full PDF report and returns it as an in-memory BytesIO
    object (so Streamlit can offer it as a direct download, without
    needing to save a temp file to disk first).

    Parameters
    ----------
    stats : dict
        Output of analyzer.get_log_statistics()
    gemini_analysis : str
        The text returned by analyzer.analyze_logs_with_gemini()
    filename : str
        Original uploaded log file name, shown in the report.

    Returns
    -------
    BytesIO
        In-memory PDF file, ready to be downloaded.
    """

    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        topMargin=2 * cm,
        bottomMargin=2 * cm,
        leftMargin=2 * cm,
        rightMargin=2 * cm,
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "TitleStyle",
        parent=styles["Title"],
        fontSize=22,
        textColor=colors.HexColor("#1E3A8A"),
        spaceAfter=6,
    )

    subtitle_style = ParagraphStyle(
        "SubtitleStyle",
        parent=styles["Normal"],
        fontSize=10,
        textColor=colors.grey,
        spaceAfter=20,
    )

    heading_style = ParagraphStyle(
        "HeadingStyle",
        parent=styles["Heading2"],
        fontSize=14,
        textColor=colors.HexColor("#1E3A8A"),
        spaceBefore=16,
        spaceAfter=8,
    )

    body_style = ParagraphStyle(
        "BodyStyle",
        parent=styles["Normal"],
        fontSize=10.5,
        leading=16,
        spaceAfter=6,
    )

    # This list will hold every element (flowable) that goes into the PDF,
    # in the order they should appear.
    elements = []

    # ---------- Title Section ----------
    elements.append(Paragraph("AI DevOps Log Analyzer", title_style))
    elements.append(
        Paragraph(
            f"Analysis Report &nbsp;|&nbsp; File: {filename} &nbsp;|&nbsp; "
            f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            subtitle_style,
        )
    )

    # ---------- Statistics Section ----------
    elements.append(Paragraph("Log Statistics", heading_style))

    table_data = [
        ["Log Level", "Count"],
        ["Total Logs", str(stats.get("total", 0))],
        ["INFO", str(stats.get("INFO", 0))],
        ["WARNING", str(stats.get("WARNING", 0))],
        ["ERROR", str(stats.get("ERROR", 0))],
        ["CRITICAL", str(stats.get("CRITICAL", 0))],
    ]

    stats_table = Table(table_data, colWidths=[8 * cm, 4 * cm])
    stats_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E3A8A")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("ALIGN", (0, 0), (-1, -1), "LEFT"),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F1F5F9")]),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
            ("TOPPADDING", (0, 0), (-1, -1), 8),
        ])
    )
    elements.append(stats_table)

    # ---------- Gemini AI Analysis Section ----------
    elements.append(Paragraph("AI Analysis (Powered by Google Gemini)", heading_style))

    cleaned_analysis = _clean_markdown_for_pdf(gemini_analysis)

    # ReportLab Paragraphs need each line separated properly; we split by
    # blank lines to create separate paragraph blocks (keeps spacing clean).
    for block in cleaned_analysis.split("\n"):
        if block.strip():
            elements.append(Paragraph(block, body_style))
        else:
            elements.append(Spacer(1, 6))

    # ---------- Footer note ----------
    elements.append(Spacer(1, 20))
    elements.append(
        Paragraph(
            "Report generated automatically by AI DevOps Log Analyzer.",
            subtitle_style,
        )
    )

    # Build the actual PDF file into the buffer.
    doc.build(elements)

    buffer.seek(0)
    return buffer
