"""High-level read API -- convenient functions for loading event logs."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from synamine.models.log import EventLog, EventLogSchema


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
