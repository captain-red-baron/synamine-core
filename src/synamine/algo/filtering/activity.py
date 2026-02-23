"""Activity-based filtering."""

from __future__ import annotations

from synamine.models.log import EventLog, EventLogSchema


def filter_by_activity(
    log: EventLog,
    activities: list[str],
    *,
    exclude: bool = False,
) -> EventLog:
    """Filter cases that contain (or exclude) specified activities.

    Parameters
    ----------
    log : EventLog
        The event log to filter.
    activities : list[str]
        Activity names to filter by.
    exclude : bool, default False
        If True, keep cases that do NOT contain the activities.

    Returns
    -------
    EventLog
        Filtered event log.
    """
    schema = log.schema
    df = log.df
    activity_set = set(activities)

    # Find case IDs that contain any of the specified activities
    cases_with = df[df[schema.activity].isin(activity_set)][schema.case_id].unique()

    if exclude:
        filtered = df[~df[schema.case_id].isin(cases_with)]
    else:
        filtered = df[df[schema.case_id].isin(cases_with)]

    return EventLog(
        filtered,
        EventLogSchema(
            case_id=schema.case_id,
            activity=schema.activity,
            timestamp=schema.timestamp,
        ),
    )
