"""CSV event log exporter."""

from __future__ import annotations

from pathlib import Path

from synamine.models.log import EventLog


def export_csv(log: EventLog, path: str | Path) -> None:
    """Export an EventLog to a CSV file.

    Parameters
    ----------
    log : EventLog
        The event log to export.
    path : str or Path
        Output file path.
    """
    log.df.to_csv(path, index=False)
