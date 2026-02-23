"""Temporal filtering."""

from __future__ import annotations

from datetime import datetime

import pandas as pd

from synamine.models.log import EventLog, EventLogSchema


def filter_by_timeframe(
    log: EventLog,
    *,
    start: datetime | None = None,
    end: datetime | None = None,
) -> EventLog:
    """Filter cases by time range.

    Keeps cases where ALL events fall within the specified range.

    Parameters
    ----------
    log : EventLog
        The event log to filter.
    start : datetime, optional
        Keep cases starting at or after this time.
    end : datetime, optional
        Keep cases ending at or before this time.

    Returns
    -------
    EventLog
        Filtered event log.
    """
    schema = log.schema
    df = log.df

    # Get min/max timestamp per case
    case_times = df.groupby(schema.case_id)[schema.timestamp].agg(["min", "max"])

    mask = pd.Series(True, index=case_times.index)
    if start is not None:
        mask = mask & (case_times["min"] >= pd.Timestamp(start))
    if end is not None:
        mask = mask & (case_times["max"] <= pd.Timestamp(end))

    valid_cases = case_times[mask].index
    filtered = df[df[schema.case_id].isin(valid_cases)]

    return EventLog(
        filtered,
        EventLogSchema(
            case_id=schema.case_id,
            activity=schema.activity,
            timestamp=schema.timestamp,
        ),
    )
