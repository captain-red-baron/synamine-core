"""Case length statistics."""

from __future__ import annotations

from synamine.models.log import EventLog


def get_case_lengths(log: EventLog) -> dict[str, int]:
    """Get number of events per case.

    Returns
    -------
    dict[str, int]
        Mapping from case_id to event count.
    """
    schema = log.schema
    result: dict[str, int] = {}

    for case_id, group in log.df.groupby(schema.case_id, sort=False):
        result[str(case_id)] = len(group)

    return result
