import pandas as pd
import pytest

import synamine
from synamine.models.dfg import DirectlyFollowsGraph
from synamine.models.log import EventLog, EventLogSchema
from synamine.models.petri_net import PetriNet
from synamine.models.process_tree import ProcessTree
from synamine.models.variant_trie import VariantTrie


def _make_log() -> EventLog:
    df = pd.DataFrame(
        {
            "case_id": ["1", "1", "1", "2", "2", "2", "3", "3", "3"],
            "activity": ["A", "B", "C", "A", "B", "C", "A", "B", "D"],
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
                ]
            ),
        }
    )
    return EventLog(df, EventLogSchema())


class TestDiscoverAPI:
    def test_discover_dfg(self):
        dfg = synamine.discover_dfg(_make_log())
        assert isinstance(dfg, DirectlyFollowsGraph)
        assert len(dfg.edges) > 0

    def test_discover_variant_trie(self):
        trie = synamine.discover_variant_trie(_make_log())
        assert isinstance(trie, VariantTrie)
        assert trie.num_variants == 2

    def test_discover_variant_trie_with_pruning(self):
        trie = synamine.discover_variant_trie(_make_log(), min_count=2)
        assert trie.num_variants == 1

    def test_discover_dfg_edges_correct(self):
        dfg = synamine.discover_dfg(_make_log())
        assert dfg.edges[("A", "B")] == 3
        assert dfg.edges[("B", "C")] == 2
        assert dfg.edges[("B", "D")] == 1

    def test_discover_petri_net_alpha(self):
        net = synamine.discover_petri_net(_make_log(), algorithm="alpha")
        assert isinstance(net, PetriNet)
        assert len(net.transitions) > 0

    def test_discover_petri_net_heuristic(self):
        net = synamine.discover_petri_net(_make_log(), algorithm="heuristic")
        assert isinstance(net, PetriNet)
        assert len(net.transitions) > 0

    def test_discover_petri_net_default_is_alpha(self):
        net_default = synamine.discover_petri_net(_make_log())
        net_alpha = synamine.discover_petri_net(_make_log(), algorithm="alpha")
        assert len(net_default.transitions) == len(net_alpha.transitions)
        assert len(net_default.places) == len(net_alpha.places)

    def test_discover_process_tree(self):
        tree = synamine.discover_process_tree(_make_log())
        assert isinstance(tree, ProcessTree)
        leaf_labels = {leaf.label for leaf in tree.leaves() if leaf.label}
        assert leaf_labels == {"A", "B", "C", "D"}

    def test_discover_process_tree_noise_threshold(self):
        tree = synamine.discover_process_tree(_make_log(), noise_threshold=0.5)
        assert isinstance(tree, ProcessTree)

    def test_convert_dfg_to_petri_net(self):
        dfg = synamine.discover_dfg(_make_log())
        net = synamine.convert_dfg_to_petri_net(dfg)
        assert isinstance(net, PetriNet)
        assert len(net.transitions) == len(dfg.activities)

    def test_invalid_algorithm_raises(self):
        with pytest.raises(ValueError, match="Unknown algorithm"):
            synamine.discover_petri_net(_make_log(), algorithm="invalid")
