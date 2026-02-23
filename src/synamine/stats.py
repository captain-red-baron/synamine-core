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


def get_case_lengths(log: EventLog) -> dict[str, int]:
    """Get number of events per case."""
    from synamine.algo.statistics.case_length import get_case_lengths as _get

    return _get(log)


def get_activity_durations(log: EventLog) -> dict[str, dict[str, float]]:
    """Get sojourn time statistics per activity."""
    from synamine.algo.statistics.activity_duration import get_activity_durations as _get

    return _get(log)


def get_waiting_times(log: EventLog) -> list[float]:
    """Get all inter-event waiting times in seconds."""
    from synamine.algo.statistics.waiting_time import get_waiting_times as _get

    return _get(log)


def get_rework(log: EventLog) -> dict[str, int]:
    """Get rework frequency per activity."""
    from synamine.algo.statistics.rework import get_rework as _get

    return _get(log)


def get_resource_workload(log: EventLog) -> dict[str, int] | None:
    """Get event count per resource."""
    from synamine.algo.statistics.resource import get_resource_workload as _get

    return _get(log)


def get_resource_activity_matrix(log: EventLog) -> dict[str, dict[str, int]] | None:
    """Get activity counts per resource."""
    from synamine.algo.statistics.resource import get_resource_activity_matrix as _get

    return _get(log)
