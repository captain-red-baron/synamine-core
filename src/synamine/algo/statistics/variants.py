"""Variant statistics."""

from __future__ import annotations

from synamine.models.log import EventLog


def get_variants(log: EventLog) -> dict[tuple[str, ...], int]:
    """Get variant frequencies from an event log.

    Returns
    -------
    dict[tuple[str, ...], int]
        Mapping from activity sequence to trace count.
    """
    schema = log.schema
    variants: dict[tuple[str, ...], int] = {}

    for _, group in log.df.groupby(schema.case_id, sort=False):
        activities = tuple(group.sort_values(schema.timestamp)[schema.activity].tolist())
        variants[activities] = variants.get(activities, 0) + 1

    return variants
