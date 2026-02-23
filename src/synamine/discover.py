"""High-level discovery API -- delegates to algorithm modules."""

from __future__ import annotations

from synamine.models.dfg import DirectlyFollowsGraph
from synamine.models.log import EventLog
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
