"""High-level read API -- convenient functions for loading event logs."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd

from synamine.models.log import EventLog, EventLogSchema


def read_dataframe(
    df: pd.DataFrame,
    *,
    case_id: str = "case_id",
    activity: str = "activity",
    timestamp: str = "timestamp",
) -> EventLog:
    """Create an EventLog from an existing pandas DataFrame.

    Parameters
    ----------
    df : pd.DataFrame
        DataFrame with at least case-id, activity, and timestamp columns.
    case_id : str, default "case_id"
        Column name for case identifiers.
    activity : str, default "activity"
        Column name for activity labels.
    timestamp : str, default "timestamp"
        Column name for timestamps.

    Returns
    -------
    EventLog
        The event log.
    """
    schema = EventLogSchema(case_id=case_id, activity=activity, timestamp=timestamp)
    return EventLog(df, schema)


def read_csv(
    path: str | Path,
    *,
    case_id: str = "case_id",
    activity: str = "activity",
    timestamp: str = "timestamp",
    **pandas_kwargs: Any,
) -> EventLog:
    """Read a CSV file into an EventLog.

    Parameters
    ----------
    path : str or Path
        Path to the CSV file.
    case_id : str, default "case_id"
        Column name for case identifiers.
    activity : str, default "activity"
        Column name for activity labels.
    timestamp : str, default "timestamp"
        Column name for timestamps.
    **pandas_kwargs
        Additional keyword arguments passed to ``pd.read_csv``.

    Returns
    -------
    EventLog
        The loaded event log.
    """
    from synamine.io.csv.importer import import_csv

    schema = EventLogSchema(case_id=case_id, activity=activity, timestamp=timestamp)
    return import_csv(path, schema=schema, **pandas_kwargs)


def read_xes(path: str | Path) -> EventLog:
    """Read a XES file into an EventLog.

    Parses IEEE 1849 XES XML format. Maps ``concept:name`` to activity,
    ``time:timestamp`` to timestamp, and trace ``concept:name`` to case_id.

    Parameters
    ----------
    path : str or Path
        Path to the XES file.

    Returns
    -------
    EventLog
        The loaded event log.
    """
    from synamine.io.xes.importer import import_xes

    return import_xes(path)
