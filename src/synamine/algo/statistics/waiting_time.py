"""Waiting time statistics."""

from __future__ import annotations

from synamine.models.log import EventLog


def get_waiting_times(log: EventLog) -> list[float]:
    """Get all inter-event waiting times across the log.

    Returns a flat list of durations (in seconds) between consecutive
    events within each case.

    Returns
    -------
    list[float]
        All waiting times in seconds.
    """
    schema = log.schema
    result: list[float] = []

    for _, group in log.df.groupby(schema.case_id, sort=False):
        sorted_group = group.sort_values(schema.timestamp)
        timestamps = sorted_group[schema.timestamp].tolist()
        for i in range(len(timestamps) - 1):
            result.append((timestamps[i + 1] - timestamps[i]).total_seconds())

    return result
