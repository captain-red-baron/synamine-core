import pandas as pd

import synamine
from synamine.models.dfg import DirectlyFollowsGraph
from synamine.models.log import EventLog, EventLogSchema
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
