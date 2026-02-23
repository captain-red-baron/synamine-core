"""Case duration statistics."""

from __future__ import annotations

from synamine.models.log import EventLog


def get_case_durations(log: EventLog) -> dict[str, float]:
    """Get case durations in seconds.

    Returns
    -------
    dict[str, float]
        Mapping from case_id to duration in seconds.
    """
    schema = log.schema
    result: dict[str, float] = {}

    for _, group in log.df.groupby(schema.case_id, sort=False):
        sorted_group = group.sort_values(schema.timestamp)
        first_ts = sorted_group.iloc[0][schema.timestamp]
        last_ts = sorted_group.iloc[-1][schema.timestamp]
        duration = (last_ts - first_ts).total_seconds()
        result[str(sorted_group.iloc[0][schema.case_id])] = duration

    return result
