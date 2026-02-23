"""Chart visualizations for process statistics."""

from __future__ import annotations

from typing import TYPE_CHECKING

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from synamine.visualization._common import infer_format

if TYPE_CHECKING:
    from matplotlib.figure import Figure

    from synamine.models.log import EventLog


def plot_activity_frequencies(log: EventLog, *, path: str | None = None) -> Figure | None:
    """Horizontal bar chart of activity frequencies.

    Parameters
    ----------
    log : EventLog
        The event log to analyze.
    path : str, optional
        File path to save the chart. If ``None``, returns the Figure.

    Returns
    -------
    Figure or None
        The matplotlib Figure if *path* is ``None``, otherwise ``None``.
    """
    from synamine.algo.statistics.activities import get_activities

    data = get_activities(log)
    sorted_items = sorted(data.items(), key=lambda x: x[1], reverse=True)
    labels = [item[0] for item in sorted_items]
    values = [item[1] for item in sorted_items]

    fig, ax = plt.subplots(figsize=(10, max(4, len(labels) * 0.4)))
    ax.barh(range(len(labels)), values, color="steelblue")
    ax.set_yticks(range(len(labels)))
    ax.set_yticklabels(labels)
    ax.invert_yaxis()
    ax.set_xlabel("Frequency")
    ax.set_title("Activity Frequencies")
    fig.tight_layout()

    return _finalize(fig, path)


def plot_case_durations(log: EventLog, *, path: str | None = None) -> Figure | None:
    """Histogram of case durations.

    Parameters
    ----------
    log : EventLog
        The event log to analyze.
    path : str, optional
        File path to save the chart. If ``None``, returns the Figure.

    Returns
    -------
    Figure or None
        The matplotlib Figure if *path* is ``None``, otherwise ``None``.
    """
    from synamine.algo.statistics.case_duration import get_case_durations

    data = get_case_durations(log)
    values_hours = [v / 3600 for v in data.values()]

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.hist(values_hours, bins="auto", color="steelblue", edgecolor="white")
    ax.set_xlabel("Duration (hours)")
    ax.set_ylabel("Number of Cases")
    ax.set_title("Case Duration Distribution")
    fig.tight_layout()

    return _finalize(fig, path)


def plot_case_lengths(log: EventLog, *, path: str | None = None) -> Figure | None:
    """Histogram of case lengths (events per case).

    Parameters
    ----------
    log : EventLog
        The event log to analyze.
    path : str, optional
        File path to save the chart. If ``None``, returns the Figure.

    Returns
    -------
    Figure or None
        The matplotlib Figure if *path* is ``None``, otherwise ``None``.
    """
    from synamine.algo.statistics.case_length import get_case_lengths

    data = get_case_lengths(log)
    values = list(data.values())

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.hist(
        values,
        bins=range(min(values), max(values) + 2),
        color="steelblue",
        edgecolor="white",
        align="left",
    )
    ax.set_xlabel("Number of Events")
    ax.set_ylabel("Number of Cases")
    ax.set_title("Case Length Distribution")
    fig.tight_layout()

    return _finalize(fig, path)


def plot_start_end_activities(log: EventLog, *, path: str | None = None) -> Figure | None:
    """Grouped horizontal bar chart of start and end activity frequencies.

    Parameters
    ----------
    log : EventLog
        The event log to analyze.
    path : str, optional
        File path to save the chart. If ``None``, returns the Figure.

    Returns
    -------
    Figure or None
        The matplotlib Figure if *path* is ``None``, otherwise ``None``.
    """
    import numpy as np

    from synamine.algo.statistics.start_end import get_end_activities, get_start_activities

    start = get_start_activities(log)
    end = get_end_activities(log)
    all_acts = sorted(set(start.keys()) | set(end.keys()))

    x = np.arange(len(all_acts))
    width = 0.35

    fig, ax = plt.subplots(figsize=(10, max(4, len(all_acts) * 0.5)))
    ax.barh(
        x - width / 2,
        [start.get(a, 0) for a in all_acts],
        width,
        label="Start",
        color="seagreen",
    )
    ax.barh(
        x + width / 2,
        [end.get(a, 0) for a in all_acts],
        width,
        label="End",
        color="coral",
    )
    ax.set_yticks(x)
    ax.set_yticklabels(all_acts)
    ax.invert_yaxis()
    ax.set_xlabel("Frequency")
    ax.set_title("Start and End Activities")
    ax.legend()
    fig.tight_layout()

    return _finalize(fig, path)


def plot_variant_frequencies(
    log: EventLog, *, path: str | None = None, top_k: int = 10
) -> Figure | None:
    """Horizontal bar chart of top-k variant frequencies.

    Parameters
    ----------
    log : EventLog
        The event log to analyze.
    path : str, optional
        File path to save the chart. If ``None``, returns the Figure.
    top_k : int, default 10
        Number of top variants to show.

    Returns
    -------
    Figure or None
        The matplotlib Figure if *path* is ``None``, otherwise ``None``.
    """
    from synamine.algo.statistics.variants import get_variants

    data = get_variants(log)
    sorted_items = sorted(data.items(), key=lambda x: x[1], reverse=True)[:top_k]
    labels = [" -> ".join(v) for v, _ in sorted_items]
    values = [c for _, c in sorted_items]

    fig, ax = plt.subplots(figsize=(12, max(4, len(labels) * 0.5)))
    ax.barh(range(len(labels)), values, color="steelblue")
    ax.set_yticks(range(len(labels)))
    ax.set_yticklabels(labels)
    ax.invert_yaxis()
    ax.set_xlabel("Frequency")
    ax.set_title(f"Top {top_k} Variant Frequencies")
    fig.tight_layout()

    return _finalize(fig, path)


def plot_cases_over_time(
    log: EventLog, *, path: str | None = None, freq: str = "W"
) -> Figure | None:
    """Line chart showing number of new cases starting per time period.

    Parameters
    ----------
    log : EventLog
        The event log to analyze.
    path : str, optional
        File path to save the chart. If ``None``, returns the Figure.
    freq : str, default "W"
        Pandas period frequency (e.g. ``"D"`` for daily, ``"W"`` for weekly,
        ``"M"`` for monthly).

    Returns
    -------
    Figure or None
        The matplotlib Figure if *path* is ``None``, otherwise ``None``.
    """
    schema = log.schema
    first_events = log.df.sort_values(schema.timestamp).groupby(schema.case_id, sort=False).first()
    case_starts = first_events[schema.timestamp]
    counts = case_starts.dt.to_period(freq).value_counts().sort_index()

    fig, ax = plt.subplots(figsize=(12, 6))
    ax.plot(
        range(len(counts)),
        counts.values,
        marker="o",
        color="steelblue",
        linewidth=2,
    )
    ax.set_xticks(range(len(counts)))
    ax.set_xticklabels([str(p) for p in counts.index], rotation=45, ha="right")
    ax.set_xlabel("Time Period")
    ax.set_ylabel("Number of Cases")
    ax.set_title("Cases Over Time")
    fig.tight_layout()

    return _finalize(fig, path)


def _finalize(fig: Figure, path: str | None) -> Figure | None:
    """Save figure to path or return it."""
    if path is not None:
        fmt = infer_format(path)
        fig.savefig(path, format=fmt, dpi=150, bbox_inches="tight")
        plt.close(fig)
        return None
    return fig
