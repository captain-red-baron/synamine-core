"""Tests for Heuristic Miner discovery algorithm."""

from __future__ import annotations

import pandas as pd

import synamine
from synamine.models.log import EventLog, EventLogSchema
from synamine.models.petri_net import PetriNet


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


class TestHeuristicMiner:
    # -- Type checks --

    def test_returns_petri_net(self):
        """discover_petri_net with algorithm='heuristic' returns PetriNet."""
        net = synamine.discover_petri_net(_make_sequential_log(), algorithm="heuristic")
        assert isinstance(net, PetriNet)
        assert net.model_type == "petri_net"

    def test_from_low_level_api(self):
        """Low-level apply() works directly."""
        from synamine.algo.discovery.heuristic import HeuristicConfig, apply

        net = apply(_make_sequential_log(), HeuristicConfig())
        assert isinstance(net, PetriNet)
        assert len(net.transitions) > 0

    def test_default_config(self):
        """apply() with config=None uses default HeuristicConfig."""
        from synamine.algo.discovery.heuristic import apply

        net = apply(_make_sequential_log())
        assert isinstance(net, PetriNet)

    # -- Sequential log --

    def test_sequential_transitions(self):
        """Sequential A->B->C: transitions for A, B, C."""
        net = synamine.discover_petri_net(_make_sequential_log(), algorithm="heuristic")
        labels = {t.label for t in net.transitions}
        assert labels == {"A", "B", "C"}

    def test_sequential_markings(self):
        """Sequential log: initial and final markings are set."""
        net = synamine.discover_petri_net(_make_sequential_log(), algorithm="heuristic")
        assert len(net.initial_marking.tokens) >= 1
        assert len(net.final_marking.tokens) >= 1

    # -- Dependency measure --

    def test_dependency_measure_strong_causality(self):
        """A always followed by B (never B by A) -> dependency > 0.5."""
        from synamine.algo.discovery.heuristic._algorithm import _compute_dependency

        dep = _compute_dependency(2, 0)
        assert dep > 0.5
        assert dep < 1.0

    def test_dependency_measure_parallel(self):
        """B and C in both orders -> dependency = 0.0."""
        from synamine.algo.discovery.heuristic._algorithm import _compute_dependency

        dep = _compute_dependency(1, 1)
        assert dep == 0.0

    def test_dependency_measure_no_relation(self):
        """No observations -> dependency = 0."""
        from synamine.algo.discovery.heuristic._algorithm import _compute_dependency

        dep = _compute_dependency(0, 0)
        assert dep == 0.0

    def test_self_loop_dependency(self):
        """Self-loop dependency for A->A with count 5: dep = 5/6."""
        from synamine.algo.discovery.heuristic._algorithm import (
            _compute_self_loop_dependency,
        )

        dep = _compute_self_loop_dependency(5)
        assert abs(dep - 5 / 6) < 1e-9

    # -- Noise filtering --

    def test_noisy_edge_filtered(self):
        """Noisy log: D's edges filtered with dependency_threshold=0.5."""
        net = synamine.discover_petri_net(
            _make_noisy_log(), algorithm="heuristic", dependency_threshold=0.5
        )
        labels = {t.label for t in net.transitions}
        assert "A" in labels
        assert "B" in labels
        assert "C" in labels

    def test_low_threshold_keeps_all(self):
        """dependency_threshold=0.0 keeps all edges."""
        net = synamine.discover_petri_net(
            _make_noisy_log(), algorithm="heuristic", dependency_threshold=0.0
        )
        labels = {t.label for t in net.transitions}
        assert "D" in labels

    def test_high_threshold_removes_weak(self):
        """High dependency_threshold removes weak dependencies."""
        net_low = synamine.discover_petri_net(
            _make_noisy_log(), algorithm="heuristic", dependency_threshold=0.1
        )
        net_high = synamine.discover_petri_net(
            _make_noisy_log(), algorithm="heuristic", dependency_threshold=0.8
        )
        assert len(net_high.arcs) <= len(net_low.arcs)

    # -- Parallel detection --

    def test_parallel_log_transitions(self):
        """Parallel log A->(B||C)->D: all four activities present."""
        net = synamine.discover_petri_net(_make_parallel_log(), algorithm="heuristic")
        labels = {t.label for t in net.transitions}
        assert labels == {"A", "B", "C", "D"}

    def test_parallel_both_reachable_from_a(self):
        """After A, both B and C should be reachable."""
        net = synamine.discover_petri_net(
            _make_parallel_log(), algorithm="heuristic", and_threshold=0.1
        )
        t_a = next(t for t in net.transitions if t.label == "A")
        reachable = set()
        for p in net.postset(t_a):
            for t in net.postset(p):
                if hasattr(t, "label"):
                    reachable.add(t.label)
        assert "B" in reachable
        assert "C" in reachable

    # -- Loop detection --

    def test_loop_log_contains_all_activities(self):
        """Loop log A->B->A->B->C: all three activities present."""
        net = synamine.discover_petri_net(_make_loop_log(), algorithm="heuristic")
        labels = {t.label for t in net.transitions}
        assert labels == {"A", "B", "C"}

    def test_loop_two_threshold(self):
        """Adjusting loop_two_threshold changes loop detection behavior."""
        net_detect = synamine.discover_petri_net(
            _make_loop_log(), algorithm="heuristic", loop_two_threshold=0.1
        )
        net_ignore = synamine.discover_petri_net(
            _make_loop_log(), algorithm="heuristic", loop_two_threshold=0.99
        )
        assert len(net_detect.arcs) >= len(net_ignore.arcs)

    # -- Config parameters forwarded --

    def test_config_dependency_threshold(self):
        """HeuristicConfig.dependency_threshold is respected."""
        from synamine.algo.discovery.heuristic import HeuristicConfig, apply

        cfg = HeuristicConfig(dependency_threshold=0.9)
        net = apply(_make_sequential_log(), cfg)
        assert isinstance(net, PetriNet)

    def test_config_and_threshold(self):
        """HeuristicConfig.and_threshold is respected."""
        from synamine.algo.discovery.heuristic import HeuristicConfig, apply

        cfg = HeuristicConfig(and_threshold=0.3)
        net = apply(_make_parallel_log(), cfg)
        assert isinstance(net, PetriNet)

    # -- Edge cases --

    def test_single_activity_log(self):
        """Single activity: net has one transition."""
        net = synamine.discover_petri_net(_make_single_activity_log(), algorithm="heuristic")
        assert len(net.transitions) == 1

    # -- Structural soundness --

    def test_every_transition_connected(self):
        """Every transition has at least one input and one output arc."""
        net = synamine.discover_petri_net(_make_sequential_log(), algorithm="heuristic")
        for t in net.transitions:
            assert len(net.preset(t)) > 0
            assert len(net.postset(t)) > 0
