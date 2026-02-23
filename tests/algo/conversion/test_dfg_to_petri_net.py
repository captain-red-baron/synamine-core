"""Tests for DFG-to-Petri-Net conversion."""

from __future__ import annotations

import pandas as pd

import synamine
from synamine.models.dfg import DirectlyFollowsGraph
from synamine.models.log import EventLog, EventLogSchema
from synamine.models.petri_net import PetriNet, Transition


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


class TestDfgToPetriNet:
    # -- Type and structure --

    def test_returns_petri_net(self):
        """convert_dfg_to_petri_net returns a PetriNet instance."""
        dfg = synamine.discover_dfg(_make_sequential_log())
        net = synamine.convert_dfg_to_petri_net(dfg)
        assert isinstance(net, PetriNet)
        assert net.model_type == "petri_net"

    def test_transition_count_matches_activities(self):
        """One transition per unique activity in the DFG."""
        dfg = synamine.discover_dfg(_make_sequential_log())
        net = synamine.convert_dfg_to_petri_net(dfg)
        transition_labels = {t.label for t in net.transitions}
        assert transition_labels == dfg.activities

    def test_transition_names_and_labels(self):
        """Each transition has name=activity and label=activity."""
        dfg = synamine.discover_dfg(_make_sequential_log())
        net = synamine.convert_dfg_to_petri_net(dfg)
        for t in net.transitions:
            assert t.label is not None
            assert t.name == t.label

    # -- Places --

    def test_places_for_edges(self):
        """Each DFG edge produces one intermediate place."""
        dfg = synamine.discover_dfg(_make_sequential_log())
        net = synamine.convert_dfg_to_petri_net(dfg)
        num_edge_places = len(dfg.edges)
        assert len(net.places) >= num_edge_places + 2

    def test_source_and_sink_places_exist(self):
        """Net has a source place (in initial marking) and sink place (in final marking)."""
        dfg = synamine.discover_dfg(_make_sequential_log())
        net = synamine.convert_dfg_to_petri_net(dfg)
        assert len(net.initial_marking.tokens) == 1
        assert len(net.final_marking.tokens) == 1
        source = next(iter(net.initial_marking.tokens.keys()))
        sink = next(iter(net.final_marking.tokens.keys()))
        assert source in net.places
        assert sink in net.places
        assert source != sink

    # -- Arcs --

    def test_arc_count(self):
        """Each DFG edge -> 2 arcs plus arcs from source/to sink."""
        dfg = synamine.discover_dfg(_make_sequential_log())
        net = synamine.convert_dfg_to_petri_net(dfg)
        num_start = len(dfg.start_activities)
        num_end = len(dfg.end_activities)
        expected_arcs = 2 * len(dfg.edges) + num_start + num_end
        assert len(net.arcs) == expected_arcs

    def test_source_connects_to_start_activities(self):
        """Source place has arcs to all start activity transitions."""
        dfg = synamine.discover_dfg(_make_sequential_log())
        net = synamine.convert_dfg_to_petri_net(dfg)
        source = next(iter(net.initial_marking.tokens.keys()))
        successors = net.postset(source)
        successor_labels = {t.label for t in successors if isinstance(t, Transition)}
        assert successor_labels == set(dfg.start_activities.keys())

    def test_end_activities_connect_to_sink(self):
        """All end activity transitions have arcs to the sink place."""
        dfg = synamine.discover_dfg(_make_sequential_log())
        net = synamine.convert_dfg_to_petri_net(dfg)
        sink = next(iter(net.final_marking.tokens.keys()))
        predecessors = net.preset(sink)
        predecessor_labels = {t.label for t in predecessors if isinstance(t, Transition)}
        assert predecessor_labels == set(dfg.end_activities.keys())

    # -- Markings --

    def test_initial_marking_has_one_token(self):
        """Initial marking has exactly 1 token on the source place."""
        dfg = synamine.discover_dfg(_make_sequential_log())
        net = synamine.convert_dfg_to_petri_net(dfg)
        source = next(iter(net.initial_marking.tokens.keys()))
        assert net.initial_marking[source] == 1

    def test_final_marking_has_one_token(self):
        """Final marking has exactly 1 token on the sink place."""
        dfg = synamine.discover_dfg(_make_sequential_log())
        net = synamine.convert_dfg_to_petri_net(dfg)
        sink = next(iter(net.final_marking.tokens.keys()))
        assert net.final_marking[sink] == 1

    # -- Edge cases --

    def test_empty_dfg(self):
        """Empty DFG produces a minimal net (source + sink, no transitions)."""
        dfg = DirectlyFollowsGraph()
        net = synamine.convert_dfg_to_petri_net(dfg)
        assert isinstance(net, PetriNet)
        assert len(net.transitions) == 0

    def test_single_activity_dfg(self):
        """DFG with one activity and no edges produces net with one transition."""
        dfg = synamine.discover_dfg(_make_single_activity_log())
        net = synamine.convert_dfg_to_petri_net(dfg)
        assert len(net.transitions) == 1
        t = next(iter(net.transitions))
        assert t.label == "A"

    def test_parallel_dfg(self):
        """DFG from parallel log produces correct number of transitions."""
        dfg = synamine.discover_dfg(_make_parallel_log())
        net = synamine.convert_dfg_to_petri_net(dfg)
        assert {t.label for t in net.transitions} == {"A", "B", "C", "D"}
