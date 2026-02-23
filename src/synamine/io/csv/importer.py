"""CSV event log importer."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd

from synamine.models.log import EventLog, EventLogSchema


def import_csv(
    path: str | Path,
    schema: EventLogSchema | None = None,
    **pandas_kwargs: Any,
) -> EventLog:
    """Import a CSV file as an EventLog.

    Parameters
    ----------
    path : str or Path
        Path to the CSV file.
    schema : EventLogSchema, optional
        Column mapping. Uses defaults (case_id, activity, timestamp) if not provided.
    **pandas_kwargs
        Additional keyword arguments passed to ``pd.read_csv``.

    Returns
    -------
    EventLog
        The loaded event log.
    """
    df = pd.read_csv(path, **pandas_kwargs)
    return EventLog(df, schema)
