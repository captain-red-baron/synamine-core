"""Activity statistics."""

from __future__ import annotations

from synamine.models.log import EventLog


def get_activities(log: EventLog) -> dict[str, int]:
    """Get activity frequencies from an event log.

    Returns
    -------
    dict[str, int]
        Mapping from activity name to occurrence count.
    """
    return log.df[log.schema.activity].value_counts().to_dict()
