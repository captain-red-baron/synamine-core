"""High-level statistics API."""

from __future__ import annotations

from synamine.models.log import EventLog


def get_variants(log: EventLog) -> dict[tuple[str, ...], int]:
    """Get variant frequencies from an event log."""
    from synamine.algo.statistics.variants import get_variants as _get_variants

    return _get_variants(log)


def get_activities(log: EventLog) -> dict[str, int]:
    """Get activity frequencies from an event log."""
    from synamine.algo.statistics.activities import get_activities as _get_activities

    return _get_activities(log)


def get_start_activities(log: EventLog) -> dict[str, int]:
    """Get start activity frequencies from an event log."""
    from synamine.algo.statistics.start_end import get_start_activities as _get_start

    return _get_start(log)


def get_end_activities(log: EventLog) -> dict[str, int]:
    """Get end activity frequencies from an event log."""
    from synamine.algo.statistics.start_end import get_end_activities as _get_end

    return _get_end(log)


def get_case_durations(log: EventLog) -> dict[str, float]:
    """Get case durations in seconds."""
    from synamine.algo.statistics.case_duration import get_case_durations as _get_durations

    return _get_durations(log)
