"""Activity duration (sojourn time) statistics."""

from __future__ import annotations

import statistics as pystats

from synamine.models.log import EventLog


def get_activity_durations(log: EventLog) -> dict[str, dict[str, float]]:
    """Get sojourn time statistics per activity.

    Sojourn time is the time between an event and the next event in the
    same case. The last event in each case is excluded.

    Returns
    -------
    dict[str, dict[str, float]]
        ``{activity: {"mean", "median", "min", "max", "stdev"}}``.
        Activities with fewer than 2 samples have ``stdev = 0.0``.
    """
    schema = log.schema
    durations: dict[str, list[float]] = {}

    for _, group in log.df.groupby(schema.case_id, sort=False):
        sorted_group = group.sort_values(schema.timestamp)
        timestamps = sorted_group[schema.timestamp].tolist()
        activities = sorted_group[schema.activity].tolist()

        for i in range(len(timestamps) - 1):
            act = activities[i]
            dt = (timestamps[i + 1] - timestamps[i]).total_seconds()
            durations.setdefault(act, []).append(dt)

    result: dict[str, dict[str, float]] = {}
    for act, vals in durations.items():
        result[act] = {
            "mean": pystats.mean(vals),
            "median": pystats.median(vals),
            "min": min(vals),
            "max": max(vals),
            "stdev": pystats.stdev(vals) if len(vals) >= 2 else 0.0,
        }
    return result
