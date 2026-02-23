"""Tests for Inductive Miner discovery algorithm."""

from __future__ import annotations

import pandas as pd

import synamine
from synamine.models.log import EventLog, EventLogSchema
from synamine.models.process_tree import Operator, ProcessTree


def _make_sequential_log() -> EventLog:
    """A -> B -> C, two identical traces."""
    df = pd.DataFrame(
        {
            "case_id": ["1", "1", "1", "2", "2", "2"],
            "activity": ["A", "B", "C", "A", "B", "C"],
            "timestamp": pd.to_datetime(
                [
                    "2024-01-01 10:00",
                    "2024-01-01 11:00",
                    "2024-01-01 12:00",
                    "2024-01-02 10:00",
                    "2024-01-02 11:00",
                    "2024-01-02 12:00",
                ]
            ),
        }
    )
    return EventLog(df, EventLogSchema())


def _make_xor_log() -> EventLog:
    """A -> (B xor C) -> D. Each trace takes one branch only."""
    df = pd.DataFrame(
        {
            "case_id": ["1", "1", "1", "2", "2", "2"],
            "activity": ["A", "B", "D", "A", "C", "D"],
            "timestamp": pd.to_datetime(
                [
                    "2024-01-01 10:00",
                    "2024-01-01 11:00",
                    "2024-01-01 12:00",
                    "2024-01-02 10:00",
                    "2024-01-02 11:00",
                    "2024-01-02 12:00",
                ]
            ),
        }
    )
    return EventLog(df, EventLogSchema())


def _make_parallel_log() -> EventLog:
    """A -> (B || C) -> D. Both orderings observed."""
    df = pd.DataFrame(
        {
            "case_id": ["1", "1", "1", "1", "2", "2", "2", "2"],
            "activity": ["A", "B", "C", "D", "A", "C", "B", "D"],
            "timestamp": pd.to_datetime(
                [
                    "2024-01-01 10:00",
                    "2024-01-01 11:00",
                    "2024-01-01 12:00",
                    "2024-01-01 13:00",
                    "2024-01-02 10:00",
                    "2024-01-02 11:00",
                    "2024-01-02 12:00",
                    "2024-01-02 13:00",
                ]
            ),
        }
    )
    return EventLog(df, EventLogSchema())


def _make_loop_log() -> EventLog:
    """A -> B -> A -> B -> C (loop on A-B)."""
    df = pd.DataFrame(
        {
            "case_id": ["1", "1", "1", "1", "1", "2", "2", "2"],
            "activity": ["A", "B", "A", "B", "C", "A", "B", "C"],
            "timestamp": pd.to_datetime(
                [
                    "2024-01-01 10:00",
                    "2024-01-01 11:00",
                    "2024-01-01 12:00",
                    "2024-01-01 13:00",
                    "2024-01-01 14:00",
                    "2024-01-02 10:00",
                    "2024-01-02 11:00",
                    "2024-01-02 12:00",
                ]
            ),
        }
    )
    return EventLog(df, EventLogSchema())


def _make_single_activity_log() -> EventLog:
    """Every trace is just [A]."""
    df = pd.DataFrame(
        {
            "case_id": ["1", "2", "3"],
            "activity": ["A", "A", "A"],
            "timestamp": pd.to_datetime(
                [
                    "2024-01-01 10:00",
                    "2024-01-02 10:00",
                    "2024-01-03 10:00",
                ]
            ),
        }
    )
    return EventLog(df, EventLogSchema())


def _make_noisy_log() -> EventLog:
    """A -> B -> C with one noisy trace A -> D -> C."""
    df = pd.DataFrame(
        {
            "case_id": [
                "1",
                "1",
                "1",
                "2",
                "2",
                "2",
                "3",
                "3",
                "3",
                "4",
                "4",
                "4",
                "5",
                "5",
                "5",
            ],
            "activity": [
                "A",
                "B",
                "C",
                "A",
                "B",
                "C",
                "A",
                "B",
                "C",
                "A",
                "B",
                "C",
                "A",
                "D",
                "C",
            ],
            "timestamp": pd.to_datetime(
                [
                    "2024-01-01 10:00",
                    "2024-01-01 11:00",
                    "2024-01-01 12:00",
                    "2024-01-02 10:00",
                    "2024-01-02 11:00",
                    "2024-01-02 12:00",
                    "2024-01-03 10:00",
                    "2024-01-03 11:00",
                    "2024-01-03 12:00",
                    "2024-01-04 10:00",
                    "2024-01-04 11:00",
                    "2024-01-04 12:00",
                    "2024-01-05 10:00",
                    "2024-01-05 11:00",
                    "2024-01-05 12:00",
                ]
            ),
        }
    )
    return EventLog(df, EventLogSchema())


def _make_complex_log() -> EventLog:
    """A -> (B || C) -> D -> (E xor F) -> G."""
    df = pd.DataFrame(
        {
            "case_id": [
                "1",
                "1",
                "1",
                "1",
                "1",
                "1",
                "2",
                "2",
                "2",
                "2",
                "2",
                "2",
                "3",
                "3",
                "3",
                "3",
                "3",
                "3",
                "4",
                "4",
                "4",
                "4",
                "4",
                "4",
            ],
            "activity": [
                "A",
                "B",
                "C",
                "D",
                "E",
                "G",
                "A",
                "C",
                "B",
                "D",
                "E",
                "G",
                "A",
                "B",
                "C",
                "D",
                "F",
                "G",
                "A",
                "C",
                "B",
                "D",
                "F",
                "G",
            ],
            "timestamp": pd.to_datetime(
                [
                    "2024-01-01 10:00",
                    "2024-01-01 11:00",
                    "2024-01-01 12:00",
                    "2024-01-01 13:00",
                    "2024-01-01 14:00",
                    "2024-01-01 15:00",
                    "2024-01-02 10:00",
                    "2024-01-02 11:00",
                    "2024-01-02 12:00",
                    "2024-01-02 13:00",
                    "2024-01-02 14:00",
                    "2024-01-02 15:00",
                    "2024-01-03 10:00",
                    "2024-01-03 11:00",
                    "2024-01-03 12:00",
                    "2024-01-03 13:00",
                    "2024-01-03 14:00",
                    "2024-01-03 15:00",
                    "2024-01-04 10:00",
                    "2024-01-04 11:00",
                    "2024-01-04 12:00",
                    "2024-01-04 13:00",
                    "2024-01-04 14:00",
                    "2024-01-04 15:00",
                ]
            ),
        }
    )
    return EventLog(df, EventLogSchema())


def _collect_operators(node: ProcessTree) -> set[Operator]:
    """Recursively collect all operators in a process tree."""
    ops: set[Operator] = set()
    if node.operator is not None:
        ops.add(node.operator)
    for c in node.children:
        ops.update(_collect_operators(c))
    return ops


def _find_operator(node: ProcessTree, op: Operator) -> ProcessTree | None:
    """Find first node with given operator."""
    if node.operator == op:
        return node
    for c in node.children:
        result = _find_operator(c, op)
        if result:
            return result
    return None


class TestInductiveMiner:
    # -- Type checks --

    def test_returns_process_tree(self):
        """discover_process_tree returns ProcessTree."""
        tree = synamine.discover_process_tree(_make_sequential_log())
        assert isinstance(tree, ProcessTree)
        assert tree.model_type == "process_tree"

    def test_from_low_level_api(self):
        """Low-level apply() works directly."""
        from synamine.algo.discovery.inductive import InductiveConfig, apply

        tree = apply(_make_sequential_log(), InductiveConfig())
        assert isinstance(tree, ProcessTree)

    def test_default_config(self):
        """apply() with config=None uses default InductiveConfig."""
        from synamine.algo.discovery.inductive import apply

        tree = apply(_make_sequential_log())
        assert isinstance(tree, ProcessTree)

    # -- Sequential log: A -> B -> C --

    def test_sequential_operator(self):
        """Sequential log produces SEQUENCE operator at root."""
        tree = synamine.discover_process_tree(_make_sequential_log())
        assert tree.operator == Operator.SEQUENCE

    def test_sequential_children(self):
        """Sequential A->B->C: root has 3 leaf children."""
        tree = synamine.discover_process_tree(_make_sequential_log())
        assert len(tree.children) == 3

    def test_sequential_leaf_labels(self):
        """Sequential A->B->C: children are leaves with labels A, B, C in order."""
        tree = synamine.discover_process_tree(_make_sequential_log())
        labels = [c.label for c in tree.children]
        assert labels == ["A", "B", "C"]

    def test_sequential_all_leaves(self):
        """Sequential A->B->C: all children are leaves."""
        tree = synamine.discover_process_tree(_make_sequential_log())
        for child in tree.children:
            assert child.is_leaf

    def test_sequential_leaves_count(self):
        """Sequential A->B->C: exactly 3 leaves total."""
        tree = synamine.discover_process_tree(_make_sequential_log())
        assert len(list(tree.leaves())) == 3

    # -- XOR log: A -> (B xor C) -> D --

    def test_xor_root_is_sequence(self):
        """XOR log: root is SEQUENCE (A, XOR, D)."""
        tree = synamine.discover_process_tree(_make_xor_log())
        assert tree.operator == Operator.SEQUENCE

    def test_xor_contains_xor_operator(self):
        """XOR log: tree contains an XOR operator node."""
        tree = synamine.discover_process_tree(_make_xor_log())
        operators = [c.operator for c in tree.children if not c.is_leaf]
        assert Operator.XOR in operators

    def test_xor_children_of_choice(self):
        """XOR log: the XOR node has B and C as children."""
        tree = synamine.discover_process_tree(_make_xor_log())
        xor_node = next(c for c in tree.children if c.operator == Operator.XOR)
        child_labels = {c.label for c in xor_node.children}
        assert child_labels == {"B", "C"}

    def test_xor_leaves_count(self):
        """XOR log A->(B xor C)->D: 4 leaves (A, B, C, D)."""
        tree = synamine.discover_process_tree(_make_xor_log())
        assert len(list(tree.leaves())) == 4

    def test_xor_outer_sequence_has_a_and_d(self):
        """XOR log: A and D are leaf children of the root SEQUENCE."""
        tree = synamine.discover_process_tree(_make_xor_log())
        leaf_labels = {c.label for c in tree.children if c.is_leaf}
        assert "A" in leaf_labels
        assert "D" in leaf_labels

    # -- Parallel log: A -> (B || C) -> D --

    def test_parallel_root_is_sequence(self):
        """Parallel log: root is SEQUENCE (A, PARALLEL, D)."""
        tree = synamine.discover_process_tree(_make_parallel_log())
        assert tree.operator == Operator.SEQUENCE

    def test_parallel_contains_parallel_operator(self):
        """Parallel log: tree contains a PARALLEL operator node."""
        tree = synamine.discover_process_tree(_make_parallel_log())
        operators = [c.operator for c in tree.children if not c.is_leaf]
        assert Operator.PARALLEL in operators

    def test_parallel_children_of_parallel(self):
        """Parallel log: the PARALLEL node has B and C as children."""
        tree = synamine.discover_process_tree(_make_parallel_log())
        par_node = next(c for c in tree.children if c.operator == Operator.PARALLEL)
        child_labels = {c.label for c in par_node.children}
        assert child_labels == {"B", "C"}

    def test_parallel_leaves_count(self):
        """Parallel log A->(B||C)->D: 4 leaves (A, B, C, D)."""
        tree = synamine.discover_process_tree(_make_parallel_log())
        assert len(list(tree.leaves())) == 4

    # -- Loop log: A -> B -> A -> B -> C --

    def test_loop_contains_loop_operator(self):
        """Loop log: tree contains a LOOP operator."""
        tree = synamine.discover_process_tree(_make_loop_log())
        assert Operator.LOOP in _collect_operators(tree)

    def test_loop_all_activities_present(self):
        """Loop log: all activities A, B, C appear as leaves."""
        tree = synamine.discover_process_tree(_make_loop_log())
        leaf_labels = {leaf.label for leaf in tree.leaves() if leaf.label is not None}
        assert leaf_labels == {"A", "B", "C"}

    def test_loop_at_least_two_children(self):
        """Loop operator has at least 2 children (body + redo)."""
        tree = synamine.discover_process_tree(_make_loop_log())
        loop = _find_operator(tree, Operator.LOOP)
        assert loop is not None
        assert len(loop.children) >= 2

    # -- Single activity --

    def test_single_activity_is_leaf(self):
        """Single activity log: tree is a leaf with label A."""
        tree = synamine.discover_process_tree(_make_single_activity_log())
        assert tree.is_leaf
        assert tree.label == "A"

    def test_single_activity_not_tau(self):
        """Single activity: tree is not tau."""
        tree = synamine.discover_process_tree(_make_single_activity_log())
        assert not tree.is_tau

    # -- Flower model fallthrough --

    def test_flower_model_for_unstructured(self):
        """Completely unstructured log falls back to a flower model."""
        df = pd.DataFrame(
            {
                "case_id": ["1", "1", "2", "2", "3", "3", "4", "4"],
                "activity": ["A", "B", "B", "A", "A", "C", "C", "A"],
                "timestamp": pd.to_datetime(
                    [
                        "2024-01-01 10:00",
                        "2024-01-01 11:00",
                        "2024-01-02 10:00",
                        "2024-01-02 11:00",
                        "2024-01-03 10:00",
                        "2024-01-03 11:00",
                        "2024-01-04 10:00",
                        "2024-01-04 11:00",
                    ]
                ),
            }
        )
        log = EventLog(df, EventLogSchema())
        tree = synamine.discover_process_tree(log)
        assert isinstance(tree, ProcessTree)
        assert tree.operator == Operator.LOOP
        leaf_labels = {leaf.label for leaf in tree.leaves() if leaf.label is not None}
        assert leaf_labels == {"A", "B", "C"}

    # -- Complex log --

    def test_complex_log_all_activities(self):
        """Complex log: all 7 activities appear as leaves."""
        tree = synamine.discover_process_tree(_make_complex_log())
        leaf_labels = {leaf.label for leaf in tree.leaves() if leaf.label is not None}
        assert leaf_labels == {"A", "B", "C", "D", "E", "F", "G"}

    def test_complex_log_has_parallel_and_xor(self):
        """Complex log A->(B||C)->D->(E xor F)->G: contains both PARALLEL and XOR."""
        tree = synamine.discover_process_tree(_make_complex_log())
        ops = _collect_operators(tree)
        assert Operator.PARALLEL in ops
        assert Operator.XOR in ops

    # -- Noise threshold --

    def test_noise_threshold_zero_default(self):
        """noise_threshold=0.0 keeps all behavior."""
        tree = synamine.discover_process_tree(_make_noisy_log(), noise_threshold=0.0)
        leaf_labels = {leaf.label for leaf in tree.leaves() if leaf.label is not None}
        assert "D" in leaf_labels

    def test_noise_threshold_filters_infrequent(self):
        """noise_threshold > 0 may filter infrequent behavior."""
        tree_all = synamine.discover_process_tree(_make_noisy_log(), noise_threshold=0.0)
        tree_filtered = synamine.discover_process_tree(_make_noisy_log(), noise_threshold=0.3)
        leaves_all = len(list(tree_all.leaves()))
        leaves_filtered = len(list(tree_filtered.leaves()))
        assert leaves_filtered <= leaves_all

    # -- Structural invariants --

    def test_no_orphan_nodes(self):
        """Every non-root node has a parent."""
        tree = synamine.discover_process_tree(_make_sequential_log())

        def _check(node: ProcessTree, is_root: bool = True) -> None:
            if not is_root:
                assert node.parent is not None
            for c in node.children:
                _check(c, is_root=False)

        _check(tree)

    def test_operator_nodes_have_children(self):
        """Every operator node has at least one child."""
        tree = synamine.discover_process_tree(_make_parallel_log())

        def _check(node: ProcessTree) -> None:
            if node.operator is not None:
                assert len(node.children) > 0
            for c in node.children:
                _check(c)

        _check(tree)

    def test_leaf_nodes_have_no_children(self):
        """Leaf nodes have no children."""
        tree = synamine.discover_process_tree(_make_sequential_log())
        for leaf in tree.leaves():
            assert len(leaf.children) == 0

    def test_to_dict_roundtrip(self):
        """Process tree can be serialized to dict."""
        tree = synamine.discover_process_tree(_make_xor_log())
        d = tree.to_dict()
        assert "operator" in d or "label" in d
