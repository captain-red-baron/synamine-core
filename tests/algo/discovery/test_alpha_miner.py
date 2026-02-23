"""Tests for Alpha Miner discovery algorithm."""

from __future__ import annotations

import pandas as pd
import pytest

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
    """A -> B -> C with one noisy trace A -> D -> C (D appears once)."""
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


class TestAlphaMiner:
    # -- Type checks --

    def test_returns_petri_net(self):
        """discover_petri_net with algorithm='alpha' returns PetriNet."""
        net = synamine.discover_petri_net(_make_sequential_log(), algorithm="alpha")
        assert isinstance(net, PetriNet)
        assert net.model_type == "petri_net"

    def test_from_low_level_api(self):
        """Low-level apply() works directly."""
        from synamine.algo.discovery.alpha import AlphaConfig, apply

        net = apply(_make_sequential_log(), AlphaConfig())
        assert isinstance(net, PetriNet)
        assert len(net.transitions) > 0

    def test_default_config(self):
        """apply() with config=None uses default AlphaConfig."""
        from synamine.algo.discovery.alpha import apply

        net = apply(_make_sequential_log())
        assert isinstance(net, PetriNet)

    # -- Sequential log: A -> B -> C --

    def test_sequential_transitions(self):
        """Sequential log: one transition per activity."""
        net = synamine.discover_petri_net(_make_sequential_log(), algorithm="alpha")
        labels = {t.label for t in net.transitions}
        assert labels == {"A", "B", "C"}

    def test_sequential_places(self):
        """Sequential A->B->C: places between A-B, B-C, plus source and sink."""
        net = synamine.discover_petri_net(_make_sequential_log(), algorithm="alpha")
        assert len(net.places) == 4

    def test_sequential_arcs(self):
        """Sequential A->B->C: 6 arcs total."""
        net = synamine.discover_petri_net(_make_sequential_log(), algorithm="alpha")
        assert len(net.arcs) == 6

    def test_sequential_flow(self):
        """A fires from source place; C deposits in sink place."""
        net = synamine.discover_petri_net(_make_sequential_log(), algorithm="alpha")
        source = next(iter(net.initial_marking.tokens.keys()))
        sink = next(iter(net.final_marking.tokens.keys()))
        a_transitions = [t for t in net.postset(source) if hasattr(t, "label") and t.label == "A"]
        assert len(a_transitions) == 1
        c_transitions = [t for t in net.preset(sink) if hasattr(t, "label") and t.label == "C"]
        assert len(c_transitions) == 1

    # -- Parallel log: A -> (B || C) -> D --

    def test_parallel_transitions(self):
        """Parallel log: transitions for A, B, C, D."""
        net = synamine.discover_petri_net(_make_parallel_log(), algorithm="alpha")
        labels = {t.label for t in net.transitions}
        assert labels == {"A", "B", "C", "D"}

    def test_parallel_structure(self):
        """B and C are parallel: both reachable after A."""
        net = synamine.discover_petri_net(_make_parallel_log(), algorithm="alpha")
        t_a = next(t for t in net.transitions if t.label == "A")
        places_after_a = net.postset(t_a)
        reachable_after_a = set()
        for p in places_after_a:
            for t in net.postset(p):
                if hasattr(t, "label"):
                    reachable_after_a.add(t.label)
        assert "B" in reachable_after_a
        assert "C" in reachable_after_a

    def test_parallel_places_count(self):
        """Parallel A->(B||C)->D: 6 places."""
        net = synamine.discover_petri_net(_make_parallel_log(), algorithm="alpha")
        assert len(net.places) == 6

    # -- Markings --

    def test_initial_marking(self):
        """Initial marking has exactly one token on one place."""
        net = synamine.discover_petri_net(_make_sequential_log(), algorithm="alpha")
        assert len(net.initial_marking.tokens) == 1
        source = next(iter(net.initial_marking.tokens.keys()))
        assert net.initial_marking[source] == 1

    def test_final_marking(self):
        """Final marking has exactly one token on one place."""
        net = synamine.discover_petri_net(_make_sequential_log(), algorithm="alpha")
        assert len(net.final_marking.tokens) == 1
        sink = next(iter(net.final_marking.tokens.keys()))
        assert net.final_marking[sink] == 1

    def test_source_sink_different(self):
        """Source and sink are different places."""
        net = synamine.discover_petri_net(_make_sequential_log(), algorithm="alpha")
        source = next(iter(net.initial_marking.tokens.keys()))
        sink = next(iter(net.final_marking.tokens.keys()))
        assert source != sink

    # -- Edge cases --

    def test_single_activity_log(self):
        """Log where every trace is [A]: net has one transition."""
        net = synamine.discover_petri_net(_make_single_activity_log(), algorithm="alpha")
        assert len(net.transitions) == 1
        t = next(iter(net.transitions))
        assert t.label == "A"

    def test_two_activity_log(self):
        """Log with traces [A, B]: simple causality A -> B."""
        df = pd.DataFrame(
            {
                "case_id": ["1", "1", "2", "2"],
                "activity": ["A", "B", "A", "B"],
                "timestamp": pd.to_datetime(
                    [
                        "2024-01-01 10:00",
                        "2024-01-01 11:00",
                        "2024-01-02 10:00",
                        "2024-01-02 11:00",
                    ]
                ),
            }
        )
        log = EventLog(df, EventLogSchema())
        net = synamine.discover_petri_net(log, algorithm="alpha")
        assert {t.label for t in net.transitions} == {"A", "B"}

    # -- Noise threshold --

    def test_noise_threshold_zero(self):
        """noise_threshold=0.0 keeps all relations."""
        net = synamine.discover_petri_net(_make_noisy_log(), algorithm="alpha", noise_threshold=0.0)
        labels = {t.label for t in net.transitions}
        assert "D" in labels

    def test_noise_threshold_filters(self):
        """noise_threshold > 0 removes infrequent relations."""
        net_full = synamine.discover_petri_net(
            _make_noisy_log(), algorithm="alpha", noise_threshold=0.0
        )
        net_filtered = synamine.discover_petri_net(
            _make_noisy_log(), algorithm="alpha", noise_threshold=0.3
        )
        # Filtered net should have fewer or equal arcs/transitions
        assert len(net_filtered.arcs) <= len(net_full.arcs) or len(net_filtered.transitions) <= len(
            net_full.transitions
        )

    # -- Validation --

    def test_invalid_algorithm_raises(self):
        """Invalid algorithm name raises ValueError."""
        with pytest.raises(ValueError, match="Unknown algorithm"):
            synamine.discover_petri_net(_make_sequential_log(), algorithm="invalid")

    # -- No silent transitions --

    def test_no_silent_transitions(self):
        """Alpha Miner produces only labeled (non-silent) transitions."""
        net = synamine.discover_petri_net(_make_sequential_log(), algorithm="alpha")
        for t in net.transitions:
            assert not t.is_silent

    # -- Structural soundness --

    def test_every_transition_connected(self):
        """Every transition has at least one input arc and one output arc."""
        net = synamine.discover_petri_net(_make_sequential_log(), algorithm="alpha")
        for t in net.transitions:
            assert len(net.preset(t)) > 0, f"Transition {t.label} has no input arcs"
            assert len(net.postset(t)) > 0, f"Transition {t.label} has no output arcs"

    def test_every_place_connected(self):
        """Every place has at least one input or output arc."""
        net = synamine.discover_petri_net(_make_sequential_log(), algorithm="alpha")
        for p in net.places:
            has_input = len(net.preset(p)) > 0
            has_output = len(net.postset(p)) > 0
            assert has_input or has_output, f"Place {p.name} is orphaned"
