"""Heuristic Miner discovery algorithm -- frequency-based noise-tolerant discovery."""

from __future__ import annotations

from collections import defaultdict

from synamine.algo.discovery.heuristic._config import HeuristicConfig
from synamine.models.dfg import DirectlyFollowsGraph
from synamine.models.log import EventLog
from synamine.models.petri_net import PetriNet


def apply(log: EventLog, config: HeuristicConfig | None = None) -> PetriNet:
    """Discover a Petri Net from an event log using the Heuristic Miner.

    Parameters
    ----------
    log : EventLog
        The event log to analyze.
    config : HeuristicConfig, optional
        Algorithm configuration.

    Returns
    -------
    PetriNet
    """
    cfg = config or HeuristicConfig()

    # Step 1: Build frequency tables
    df_count, start_count, end_count, loop_two = _build_frequency_tables(log)

    # Step 2: Compute dependency measures and build causal net
    causal_edges = _build_causal_net(
        df_count,
        loop_two,
        cfg.dependency_threshold,
        cfg.loop_two_threshold,
    )

    # Step 3: Build DFG from causal net and convert to Petri Net
    dfg = _build_dfg_from_causal_net(causal_edges, start_count, end_count)

    # Step 4: Convert to Petri Net using DFG-to-Petri-Net conversion
    from synamine.algo.conversion.dfg_to_petri_net import convert

    net = convert(dfg)
    net.name = "heuristic_miner"
    return net


def _build_frequency_tables(
    log: EventLog,
) -> tuple[
    dict[str, dict[str, int]],
    dict[str, int],
    dict[str, int],
    dict[str, dict[str, int]],
]:
    """Build frequency tables from event log.

    Returns
    -------
    tuple
        (df_count, start_count, end_count, loop_two)
    """
    schema = log.schema
    df = log.df

    df_count: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    start_count: dict[str, int] = defaultdict(int)
    end_count: dict[str, int] = defaultdict(int)
    loop_two: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))

    for _, group in df.groupby(schema.case_id, sort=False):
        activities = group.sort_values(schema.timestamp)[schema.activity].tolist()

        if not activities:
            continue

        start_count[activities[0]] += 1
        end_count[activities[-1]] += 1

        for i, act in enumerate(activities):
            if i < len(activities) - 1:
                df_count[act][activities[i + 1]] += 1
            if i < len(activities) - 2 and activities[i] == activities[i + 2]:
                loop_two[act][activities[i + 1]] += 1

    return dict(df_count), dict(start_count), dict(end_count), dict(loop_two)


def _compute_dependency(count_ab: int, count_ba: int) -> float:
    """Compute the dependency measure between two activities.

    Parameters
    ----------
    count_ab : int
        Number of times A is directly followed by B.
    count_ba : int
        Number of times B is directly followed by A.

    Returns
    -------
    float
        Dependency measure in range (-1, 1).
    """
    return (count_ab - count_ba) / (count_ab + count_ba + 1)


def _compute_self_loop_dependency(count_aa: int) -> float:
    """Compute the dependency measure for a self-loop.

    Parameters
    ----------
    count_aa : int
        Number of times A is directly followed by A.

    Returns
    -------
    float
        Self-loop dependency measure in range [0, 1).
    """
    return count_aa / (count_aa + 1)


def _build_causal_net(
    df_count: dict[str, dict[str, int]],
    loop_two: dict[str, dict[str, int]],
    dependency_threshold: float,
    loop_two_threshold: float,
) -> set[tuple[str, str]]:
    """Build the causal net by filtering edges based on dependency measures."""
    causal_edges: set[tuple[str, str]] = set()

    # Collect all activities
    all_activities: set[str] = set()
    for a, targets in df_count.items():
        all_activities.add(a)
        all_activities.update(targets.keys())

    for a in all_activities:
        for b in all_activities:
            count_ab = df_count.get(a, {}).get(b, 0)
            count_ba = df_count.get(b, {}).get(a, 0)

            if count_ab == 0 and count_ba == 0:
                continue

            if a == b:
                # Self-loop
                dep = _compute_self_loop_dependency(count_ab)
                if dep >= dependency_threshold:
                    causal_edges.add((a, b))
            else:
                # Regular dependency
                dep = _compute_dependency(count_ab, count_ba)
                if dep >= dependency_threshold:
                    causal_edges.add((a, b))

                # Check length-2 loops
                l2_ab = loop_two.get(a, {}).get(b, 0)
                l2_ba = loop_two.get(b, {}).get(a, 0)
                if l2_ab + l2_ba > 0:
                    loop_dep = (l2_ab + l2_ba) / (l2_ab + l2_ba + 1)
                    if loop_dep >= loop_two_threshold:
                        causal_edges.add((a, b))

    return causal_edges


def _build_dfg_from_causal_net(
    causal_edges: set[tuple[str, str]],
    start_count: dict[str, int],
    end_count: dict[str, int],
) -> DirectlyFollowsGraph:
    """Build a DFG from the causal net edges."""
    dfg = DirectlyFollowsGraph()

    for src, tgt in causal_edges:
        dfg.add_edge(src, tgt)

    # Set start and end activities
    dfg.start_activities = dict(start_count)
    dfg.end_activities = dict(end_count)

    return dfg
