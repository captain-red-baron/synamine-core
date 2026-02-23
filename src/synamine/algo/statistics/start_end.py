"""Start and end activity statistics."""

from __future__ import annotations

from synamine.models.log import EventLog


def get_start_activities(log: EventLog) -> dict[str, int]:
    """Get start activity frequencies from an event log.

    Returns
    -------
    dict[str, int]
        Mapping from activity name to count of cases starting with it.
    """
    schema = log.schema
    result: dict[str, int] = {}

    for _, group in log.df.groupby(schema.case_id, sort=False):
        first = group.sort_values(schema.timestamp).iloc[0][schema.activity]
        result[first] = result.get(first, 0) + 1

    return result


def get_end_activities(log: EventLog) -> dict[str, int]:
    """Get end activity frequencies from an event log.

    Returns
    -------
    dict[str, int]
        Mapping from activity name to count of cases ending with it.
    """
    schema = log.schema
    result: dict[str, int] = {}

    for _, group in log.df.groupby(schema.case_id, sort=False):
        last = group.sort_values(schema.timestamp).iloc[-1][schema.activity]
        result[last] = result.get(last, 0) + 1

    return result
