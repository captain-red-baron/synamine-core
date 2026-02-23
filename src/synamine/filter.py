"""High-level filtering API."""

from __future__ import annotations

from collections.abc import Sequence
from datetime import datetime

from synamine.models.log import EventLog


def filter_by_activity(
    log: EventLog,
    activities: list[str],
    *,
    exclude: bool = False,
) -> EventLog:
    """Filter cases by activity presence."""
    from synamine.algo.filtering.activity import filter_by_activity as _filter

    return _filter(log, activities, exclude=exclude)


def filter_by_timeframe(
    log: EventLog,
    *,
    start: datetime | None = None,
    end: datetime | None = None,
) -> EventLog:
    """Filter cases by time range."""
    from synamine.algo.filtering.temporal import filter_by_timeframe as _filter

    return _filter(log, start=start, end=end)


def filter_by_variant(
    log: EventLog,
    *,
    top_k: int | None = None,
    variants: Sequence[tuple[str, ...]] | None = None,
) -> EventLog:
    """Filter cases by variant."""
    from synamine.algo.filtering.variant import filter_by_variant as _filter

    return _filter(log, top_k=top_k, variants=variants)
