from synamine.models.dfg import DirectlyFollowsGraph


class TestDFG:
    def test_add_edge(self):
        dfg = DirectlyFollowsGraph()
        dfg.add_edge("A", "B", 5)
        assert dfg.edges[("A", "B")] == 5

    def test_add_edge_accumulates(self):
        dfg = DirectlyFollowsGraph()
        dfg.add_edge("A", "B", 3)
        dfg.add_edge("A", "B", 2)
        assert dfg.edges[("A", "B")] == 5

    def test_add_edge_default_count(self):
        dfg = DirectlyFollowsGraph()
        dfg.add_edge("A", "B")
        assert dfg.edges[("A", "B")] == 1

    def test_activities(self):
        dfg = DirectlyFollowsGraph()
        dfg.add_edge("A", "B")
        dfg.add_edge("B", "C")
        assert dfg.activities == {"A", "B", "C"}

    def test_activities_includes_start_end(self):
        dfg = DirectlyFollowsGraph()
        dfg.start_activities = {"X": 1}
        dfg.end_activities = {"Y": 1}
        assert "X" in dfg.activities
        assert "Y" in dfg.activities

    def test_successors(self):
        dfg = DirectlyFollowsGraph()
        dfg.add_edge("A", "B", 3)
        dfg.add_edge("A", "C", 2)
        assert dfg.get_successors("A") == {"B": 3, "C": 2}

    def test_successors_empty(self):
        dfg = DirectlyFollowsGraph()
        dfg.add_edge("A", "B", 3)
        assert dfg.get_successors("B") == {}

    def test_predecessors(self):
        dfg = DirectlyFollowsGraph()
        dfg.add_edge("A", "C", 3)
        dfg.add_edge("B", "C", 2)
        assert dfg.get_predecessors("C") == {"A": 3, "B": 2}

    def test_filter_by_frequency(self):
        dfg = DirectlyFollowsGraph()
        dfg.add_edge("A", "B", 10)
        dfg.add_edge("A", "C", 2)
        filtered = dfg.filter_by_frequency(5)
        assert ("A", "B") in filtered.edges
        assert ("A", "C") not in filtered.edges

    def test_filter_preserves_start_end(self):
        dfg = DirectlyFollowsGraph()
        dfg.add_edge("A", "B", 10)
        dfg.start_activities = {"A": 10}
        dfg.end_activities = {"B": 10}
        filtered = dfg.filter_by_frequency(5)
        assert filtered.start_activities == {"A": 10}
        assert filtered.end_activities == {"B": 10}

    def test_model_type(self):
        assert DirectlyFollowsGraph().model_type == "dfg"

    def test_to_dict(self):
        dfg = DirectlyFollowsGraph()
        dfg.add_edge("A", "B", 5)
        dfg.start_activities = {"A": 5}
        d = dfg.to_dict()
        assert "A->B" in d["edges"]
        assert d["start_activities"]["A"] == 5

    def test_empty_dfg(self):
        dfg = DirectlyFollowsGraph()
        assert dfg.activities == set()
        assert dfg.edges == {}
        assert dfg.to_dict()["edges"] == {}
