"""Variant-based filtering."""

from __future__ import annotations

from collections.abc import Sequence

from synamine.algo.statistics.variants import get_variants
from synamine.models.log import EventLog, EventLogSchema


def filter_by_variant(
    log: EventLog,
    *,
    top_k: int | None = None,
    variants: Sequence[tuple[str, ...]] | None = None,
) -> EventLog:
    """Filter cases by variant.

    Parameters
    ----------
    log : EventLog
        The event log to filter.
    top_k : int, optional
        Keep only the top K most frequent variants.
    variants : sequence of tuple[str, ...], optional
        Keep only cases matching these specific variants.

    Returns
    -------
    EventLog
        Filtered event log.
    """
    schema = log.schema
    df = log.df

    if variants is not None:
        allowed = set(variants)
    elif top_k is not None:
        variant_counts = get_variants(log)
        sorted_variants = sorted(variant_counts.items(), key=lambda x: x[1], reverse=True)
        allowed = {v for v, _ in sorted_variants[:top_k]}
    else:
        return log

    # Build case_id -> variant mapping
    keep_cases = []
    for case_id, group in df.groupby(schema.case_id, sort=False):
        activities = tuple(group.sort_values(schema.timestamp)[schema.activity].tolist())
        if activities in allowed:
            keep_cases.append(case_id)

    filtered = df[df[schema.case_id].isin(keep_cases)]

    return EventLog(
        filtered,
        EventLogSchema(
            case_id=schema.case_id,
            activity=schema.activity,
            timestamp=schema.timestamp,
        ),
    )
