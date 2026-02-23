"""Variant Trie -- prefix tree of trace variants for dendrogram visualization."""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass, field
from typing import Any

from synamine.models.log import EventLog


@dataclass
class VariantTrieNode:
    """A node in the variant trie."""

    activity: str | None = None  # None for root node
    count: int = 0  # Number of traces passing through this node
    end_count: int = 0  # Number of traces ending at this node
    depth: int = 0
    children: dict[str, VariantTrieNode] = field(default_factory=dict)
    parent: VariantTrieNode | None = field(default=None, repr=False, compare=False)

    @property
    def is_root(self) -> bool:
        return self.activity is None

    @property
    def is_leaf(self) -> bool:
        return len(self.children) == 0

    @property
    def is_branching(self) -> bool:
        """True if this node has more than one child (a divergence point)."""
        return len(self.children) > 1

    @property
    def frequency(self) -> float:
        """Proportion of total traces passing through this node."""
        root = self
        while root.parent is not None:
            root = root.parent
        return self.count / root.count if root.count > 0 else 0.0

    def __repr__(self) -> str:
        label = self.activity or "ROOT"
        return f"TrieNode({label}, count={self.count}, children={len(self.children)})"


@dataclass
class VariantTrie:
    """A prefix tree of trace variants.

    Built from an EventLog, each path root->leaf represents a unique process variant.
    Branch points reveal where executions diverge. Designed for dendrogram visualization.

    Example
    -------
    >>> import synamine
    >>> log = synamine.read_csv("orders.csv")
    >>> trie = synamine.discover_variant_trie(log)
    >>> print(trie)
    VariantTrie(variants=5, traces=1000, max_depth=8)
    >>> synamine.view_variant_trie(trie)  # Opens dendrogram
    """

    root: VariantTrieNode = field(default_factory=VariantTrieNode)

    @property
    def model_type(self) -> str:
        return "variant_trie"

    @property
    def num_variants(self) -> int:
        """Count of unique variants (leaf nodes)."""
        return sum(1 for _ in self.leaves())

    @property
    def num_traces(self) -> int:
        """Total traces represented in the trie."""
        return self.root.count

    @property
    def max_depth(self) -> int:
        """Length of the longest variant."""
        return max((n.depth for n in self.leaves()), default=0)

    # ── Construction ──

    @classmethod
    def from_log(cls, log: EventLog) -> VariantTrie:
        """Build a variant trie from an event log.

        Parameters
        ----------
        log : EventLog
            The event log to build the trie from.

        Returns
        -------
        VariantTrie
            The constructed prefix tree.
        """
        trie = cls()
        df = log.df
        schema = log.schema

        for _, group in df.groupby(schema.case_id, sort=False):
            activities = group.sort_values(schema.timestamp)[schema.activity].tolist()
            trie._insert(activities)

        return trie

    def _insert(self, activities: list[str]) -> None:
        """Insert a single trace (activity sequence) into the trie."""
        self.root.count += 1
        node = self.root
        for i, activity in enumerate(activities):
            if activity not in node.children:
                child = VariantTrieNode(
                    activity=activity,
                    depth=i + 1,
                    parent=node,
                )
                node.children[activity] = child
            node = node.children[activity]
            node.count += 1
        node.end_count += 1

    # ── Traversal ──

    def leaves(self) -> Iterator[VariantTrieNode]:
        """Yield all leaf nodes (variant endpoints)."""

        def _walk(node: VariantTrieNode) -> Iterator[VariantTrieNode]:
            if node.is_leaf and not node.is_root:
                yield node
            for child in node.children.values():
                yield from _walk(child)

        yield from _walk(self.root)

    def branches(self) -> Iterator[VariantTrieNode]:
        """Yield all branching nodes (divergence points)."""

        def _walk(node: VariantTrieNode) -> Iterator[VariantTrieNode]:
            if node.is_branching:
                yield node
            for child in node.children.values():
                yield from _walk(child)

        yield from _walk(self.root)

    def variants(self) -> Iterator[tuple[tuple[str, ...], int]]:
        """Yield all variants as (activity_sequence, count) tuples, sorted by count descending."""
        result: list[tuple[tuple[str, ...], int]] = []

        def _walk(node: VariantTrieNode, path: list[str]) -> None:
            if node.activity is not None:
                path.append(node.activity)
            if node.end_count > 0:
                result.append((tuple(path), node.end_count))
            for child in node.children.values():
                _walk(child, path.copy())

        _walk(self.root, [])
        result.sort(key=lambda x: x[1], reverse=True)
        yield from result

    def prune(self, min_count: int) -> VariantTrie:
        """Return a new trie with nodes below min_count removed.

        Prunes at the node level: any branch where the node count drops
        below min_count is cut off. This preserves the full structure of
        high-traffic paths and keeps the root count from the original trie
        so that percentages remain relative to the full log.
        """
        new_trie = VariantTrie()
        new_trie.root = self._prune_node(self.root, min_count)
        return new_trie

    @staticmethod
    def _prune_node(node: VariantTrieNode, min_count: int) -> VariantTrieNode:
        """Recursively copy a node, dropping children below min_count."""
        new_node = VariantTrieNode(
            activity=node.activity,
            count=node.count,
            end_count=node.end_count,
            depth=node.depth,
        )
        for key, child in node.children.items():
            if child.count >= min_count:
                pruned_child = VariantTrie._prune_node(child, min_count)
                pruned_child.parent = new_node
                new_node.children[key] = pruned_child
        return new_node

    # ── Serialization ──

    def to_dict(self) -> dict[str, Any]:
        def _node_to_dict(node: VariantTrieNode) -> dict[str, Any]:
            d: dict[str, Any] = {
                "activity": node.activity,
                "count": node.count,
                "end_count": node.end_count,
            }
            if node.children:
                d["children"] = {k: _node_to_dict(v) for k, v in node.children.items()}
            return d

        return _node_to_dict(self.root)

    def __repr__(self) -> str:
        return (
            f"VariantTrie(variants={self.num_variants}, "
            f"traces={self.num_traces}, max_depth={self.max_depth})"
        )
