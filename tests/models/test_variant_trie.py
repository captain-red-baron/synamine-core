import pandas as pd

from synamine.models.log import EventLog, EventLogSchema
from synamine.models.variant_trie import VariantTrie, VariantTrieNode


class TestVariantTrieNode:
    def test_root_node(self):
        n = VariantTrieNode()
        assert n.is_root
        assert n.is_leaf

    def test_non_root_node(self):
        n = VariantTrieNode(activity="A")
        assert not n.is_root

    def test_branching_detection(self):
        root = VariantTrieNode()
        root.children["A"] = VariantTrieNode(activity="A")
        root.children["B"] = VariantTrieNode(activity="B")
        assert root.is_branching

    def test_not_branching_single_child(self):
        root = VariantTrieNode()
        root.children["A"] = VariantTrieNode(activity="A")
        assert not root.is_branching

    def test_repr(self):
        n = VariantTrieNode(activity="A", count=5)
        r = repr(n)
        assert "A" in r
        assert "5" in r


def _make_log() -> EventLog:
    df = pd.DataFrame(
        {
            "case_id": ["1", "1", "1", "2", "2", "2", "3", "3", "3", "4", "4", "4"],
            "activity": ["A", "B", "C", "A", "B", "C", "A", "B", "D", "A", "C", "D"],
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
                ]
            ),
        }
    )
    return EventLog(df, EventLogSchema())


class TestVariantTrie:
    def test_from_log_counts(self):
        trie = VariantTrie.from_log(_make_log())
        assert trie.num_traces == 4
        assert trie.num_variants == 3

    def test_root_count(self):
        trie = VariantTrie.from_log(_make_log())
        assert trie.root.count == 4

    def test_variants_sorted_by_count(self):
        trie = VariantTrie.from_log(_make_log())
        variants = list(trie.variants())
        assert variants[0] == (("A", "B", "C"), 2)
        assert len(variants) == 3

    def test_max_depth(self):
        trie = VariantTrie.from_log(_make_log())
        assert trie.max_depth == 3

    def test_prune(self):
        trie = VariantTrie.from_log(_make_log())
        pruned = trie.prune(min_count=2)
        assert pruned.num_variants == 1
        # Root count preserved from original trie for correct percentages
        assert pruned.num_traces == 4

    def test_leaves(self):
        trie = VariantTrie.from_log(_make_log())
        assert len(list(trie.leaves())) == 3

    def test_branches(self):
        trie = VariantTrie.from_log(_make_log())
        assert len(list(trie.branches())) >= 1

    def test_frequency(self):
        trie = VariantTrie.from_log(_make_log())
        a_node = trie.root.children["A"]
        assert a_node.frequency == 1.0

    def test_frequency_child(self):
        trie = VariantTrie.from_log(_make_log())
        b_node = trie.root.children["A"].children["B"]
        assert b_node.frequency == 0.75  # 3 out of 4

    def test_model_type(self):
        assert VariantTrie().model_type == "variant_trie"

    def test_to_dict(self):
        trie = VariantTrie.from_log(_make_log())
        d = trie.to_dict()
        assert d["activity"] is None
        assert d["count"] == 4
        assert "children" in d

    def test_repr(self):
        trie = VariantTrie.from_log(_make_log())
        r = repr(trie)
        assert "variants=3" in r
        assert "traces=4" in r
        assert "max_depth=3" in r

    def test_empty_trie(self):
        trie = VariantTrie()
        assert trie.num_traces == 0
        assert trie.num_variants == 0
        assert trie.max_depth == 0
