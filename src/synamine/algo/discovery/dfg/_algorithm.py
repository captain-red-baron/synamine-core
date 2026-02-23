"""DFG discovery algorithm -- construct DFG from event log."""

from __future__ import annotations

from synamine.algo.discovery.dfg._config import DfgConfig
from synamine.models.dfg import DirectlyFollowsGraph
from synamine.models.log import EventLog


def apply(log: EventLog, config: DfgConfig | None = None) -> DirectlyFollowsGraph:
    """Discover a Directly-Follows Graph from an event log.

    Parameters
    ----------
    log : EventLog
        The event log to analyze.
    config : DfgConfig, optional
        Algorithm configuration.

    Returns
    -------
    DirectlyFollowsGraph
        The discovered DFG with edge frequencies, start/end activities.
    """
    cfg = config or DfgConfig()
    dfg = DirectlyFollowsGraph()
    schema = log.schema
    df = log.df

    for _, group in df.groupby(schema.case_id, sort=False):
        sorted_group = group.sort_values(schema.timestamp)
        activities = sorted_group[schema.activity].tolist()

        if not activities:
            continue

        # Start activity
        start = activities[0]
        dfg.start_activities[start] = dfg.start_activities.get(start, 0) + 1

        # End activity
        end = activities[-1]
        dfg.end_activities[end] = dfg.end_activities.get(end, 0) + 1

        # Directly-follows edges
        for i in range(len(activities) - 1):
            dfg.add_edge(activities[i], activities[i + 1])

    # Apply noise threshold filtering if configured
    if cfg.noise_threshold > 0:
        max_freq = max(dfg.edges.values()) if dfg.edges else 0
        min_count = int(max_freq * cfg.noise_threshold)
        if min_count > 0:
            dfg = dfg.filter_by_frequency(min_count)

    return dfg
