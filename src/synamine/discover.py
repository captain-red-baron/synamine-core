"""High-level discovery API -- delegates to algorithm modules."""

from __future__ import annotations

from synamine.models.dfg import DirectlyFollowsGraph
from synamine.models.log import EventLog
from synamine.models.petri_net import PetriNet
from synamine.models.process_tree import ProcessTree
from synamine.models.variant_trie import VariantTrie


def discover_dfg(log: EventLog, *, noise_threshold: float = 0.0) -> DirectlyFollowsGraph:
    """Discover a Directly-Follows Graph from an event log.

    Parameters
    ----------
    log : EventLog
        The event log to analyze.
    noise_threshold : float, default 0.0
        Edges with frequency below this proportion of the max are removed.

    Returns
    -------
    DirectlyFollowsGraph
        The discovered DFG with edge frequencies.
    """
    from synamine.algo.discovery.dfg import DfgConfig, apply

    config = DfgConfig(noise_threshold=noise_threshold)
    return apply(log, config)


def discover_variant_trie(log: EventLog, *, min_count: int = 1) -> VariantTrie:
    """Build a variant trie (prefix tree) from an event log.

    The trie represents all trace variants as a tree structure where
    shared prefixes are merged. Designed for dendrogram visualization.

    Parameters
    ----------
    log : EventLog
        The event log to analyze.
    min_count : int, default 1
        Prune variants with fewer than this many traces.

    Returns
    -------
    VariantTrie
        The variant prefix tree.
    """
    trie = VariantTrie.from_log(log)
    if min_count > 1:
        trie = trie.prune(min_count)
    return trie


def discover_petri_net(
    log: EventLog,
    *,
    algorithm: str = "alpha",
    noise_threshold: float = 0.0,
    dependency_threshold: float = 0.5,
    and_threshold: float = 0.65,
    loop_two_threshold: float = 0.5,
) -> PetriNet:
    """Discover a Petri Net from an event log.

    Parameters
    ----------
    log : EventLog
        The event log to analyze.
    algorithm : str, default "alpha"
        Discovery algorithm to use ("alpha" or "heuristic").
    noise_threshold : float, default 0.0
        Filter infrequent edges (0.0 = keep all).
    dependency_threshold : float, default 0.5
        Heuristic Miner: minimum dependency measure to keep an edge.
    and_threshold : float, default 0.65
        Heuristic Miner: threshold for AND-split/join detection.
    loop_two_threshold : float, default 0.5
        Heuristic Miner: threshold for length-2 loop detection.

    Returns
    -------
    PetriNet
    """
    if algorithm == "alpha":
        from synamine.algo.discovery.alpha import AlphaConfig, apply

        config = AlphaConfig(noise_threshold=noise_threshold)
        return apply(log, config)
    elif algorithm == "heuristic":
        from synamine.algo.discovery.heuristic import HeuristicConfig
        from synamine.algo.discovery.heuristic import apply as h_apply

        config_h = HeuristicConfig(
            noise_threshold=noise_threshold,
            dependency_threshold=dependency_threshold,
            and_threshold=and_threshold,
            loop_two_threshold=loop_two_threshold,
        )
        return h_apply(log, config_h)
    else:
        msg = f"Unknown algorithm: {algorithm!r}. Choose 'alpha' or 'heuristic'."
        raise ValueError(msg)


def discover_process_tree(
    log: EventLog,
    *,
    noise_threshold: float = 0.0,
) -> ProcessTree:
    """Discover a Process Tree from an event log using the Inductive Miner.

    Parameters
    ----------
    log : EventLog
        The event log to analyze.
    noise_threshold : float, default 0.0
        Filter infrequent edges (0.0 = keep all, 0.2 = remove bottom 20%).

    Returns
    -------
    ProcessTree
    """
    from synamine.algo.discovery.inductive import InductiveConfig, apply

    config = InductiveConfig(noise_threshold=noise_threshold)
    return apply(log, config)


def convert_dfg_to_petri_net(dfg: DirectlyFollowsGraph) -> PetriNet:
    """Convert a Directly-Follows Graph to a Petri Net.

    Parameters
    ----------
    dfg : DirectlyFollowsGraph
        The DFG to convert.

    Returns
    -------
    PetriNet
        A Petri Net with one transition per activity.
    """
    from synamine.algo.conversion.dfg_to_petri_net import convert

    return convert(dfg)
