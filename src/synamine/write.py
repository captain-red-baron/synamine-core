"""High-level write API -- convenient functions for exporting event logs."""

from __future__ import annotations

from pathlib import Path

from synamine.models.log import EventLog


def write_csv(log: EventLog, path: str | Path) -> None:
    """Write an EventLog to a CSV file.

    Parameters
    ----------
    log : EventLog
        The event log to export.
    path : str or Path
        Output file path.
    """
    from synamine.io.csv.exporter import export_csv

    export_csv(log, path)


def write_xes(log: EventLog, path: str | Path) -> None:
    """Write an EventLog to a XES file.

    Parameters
    ----------
    log : EventLog
        The event log to export.
    path : str or Path
        Output file path.
    """
    from synamine.io.xes.exporter import export_xes

    export_xes(log, path)
