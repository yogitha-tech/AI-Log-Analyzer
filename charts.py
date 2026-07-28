"""
charts.py
---------
This file builds the visual charts (Bar Chart + Pie Chart) shown on
the dashboard, using Plotly.

Plotly is a charting library that creates interactive charts
(you can hover, zoom, etc.) and works very well inside Streamlit.
"""

import plotly.graph_objects as go

# Consistent colors for each log level, used across both charts.
LEVEL_COLORS = {
    "INFO": "#3B82F6",       # Blue
    "WARNING": "#F59E0B",    # Orange
    "ERROR": "#EF4444",      # Red
    "CRITICAL": "#7C3AED",   # Purple
}


def create_bar_chart(stats: dict):
    """
    Creates a bar chart showing the count of each log level.

    Parameters
    ----------
    stats : dict
        Output of analyzer.get_log_statistics()

    Returns
    -------
    plotly.graph_objects.Figure
    """
    levels = ["INFO", "WARNING", "ERROR", "CRITICAL"]
    counts = [stats.get(level, 0) for level in levels]
    colors = [LEVEL_COLORS[level] for level in levels]

    fig = go.Figure(
        data=[
            go.Bar(
                x=levels,
                y=counts,
                marker_color=colors,
                text=counts,
                textposition="outside",
            )
        ]
    )

    fig.update_layout(
        title="Log Count by Level",
        xaxis_title="Log Level",
        yaxis_title="Count",
        template="plotly_white",
        height=400,
    )

    return fig


def create_pie_chart(stats: dict):
    """
    Creates a pie chart showing the percentage distribution of log levels.

    Parameters
    ----------
    stats : dict
        Output of analyzer.get_log_statistics()

    Returns
    -------
    plotly.graph_objects.Figure
    """
    levels = ["INFO", "WARNING", "ERROR", "CRITICAL"]
    counts = [stats.get(level, 0) for level in levels]
    colors = [LEVEL_COLORS[level] for level in levels]

    fig = go.Figure(
        data=[
            go.Pie(
                labels=levels,
                values=counts,
                marker=dict(colors=colors),
                hole=0.4,  # Makes it a "donut" style chart, looks more modern.
            )
        ]
    )

    fig.update_layout(
        title="Log Level Distribution",
        template="plotly_white",
        height=400,
    )

    return fig
