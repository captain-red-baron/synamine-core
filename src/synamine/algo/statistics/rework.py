"""Rework statistics."""

from __future__ import annotations

from synamine.models.log import EventLog


def get_rework(log: EventLog) -> dict[str, int]:
    """Get rework frequency per activity.

    Rework means an activity appears more than once within the same case.

    Returns
    -------
    dict[str, int]
        Mapping from activity name to count of cases with rework.
    """
    schema = log.schema
    result: dict[str, int] = {}

    for _, group in log.df.groupby(schema.case_id, sort=False):
        activity_counts = group[schema.activity].value_counts()
        for act, count in activity_counts.items():
            if count > 1:
                result[act] = result.get(act, 0) + 1

    return result
