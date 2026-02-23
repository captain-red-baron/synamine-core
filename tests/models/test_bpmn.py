from synamine.models.bpmn import BpmnGraph, BpmnNodeType


class TestBpmnGraph:
    def test_add_node(self):
        g = BpmnGraph(name="test")
        n = g.add_node("n1", "Start", BpmnNodeType.START_EVENT)
        assert n in g.nodes

    def test_add_edge(self):
        g = BpmnGraph(name="test")
        n1 = g.add_node("n1", "Start", BpmnNodeType.START_EVENT)
        n2 = g.add_node("n2", "Task A", BpmnNodeType.TASK)
        e = g.add_edge("e1", n1, n2)
        assert e in g.edges

    def test_get_start_end_events(self):
        g = BpmnGraph(name="test")
        s = g.add_node("s", "Start", BpmnNodeType.START_EVENT)
        g.add_node("t", "Task", BpmnNodeType.TASK)
        e = g.add_node("e", "End", BpmnNodeType.END_EVENT)
        assert g.get_start_events() == [s]
        assert g.get_end_events() == [e]

    def test_no_start_events(self):
        g = BpmnGraph(name="test")
        g.add_node("t", "Task", BpmnNodeType.TASK)
        assert g.get_start_events() == []

    def test_model_type(self):
        assert BpmnGraph().model_type == "bpmn"

    def test_to_dict(self):
        g = BpmnGraph(name="test")
        g.add_node("n1", "Start", BpmnNodeType.START_EVENT)
        d = g.to_dict()
        assert d["name"] == "test"
        assert len(d["nodes"]) == 1

    def test_node_hashing(self):
        from synamine.models.bpmn import BpmnNode

        n1 = BpmnNode(id="n1", name="A", node_type=BpmnNodeType.TASK)
        n2 = BpmnNode(id="n1", name="A", node_type=BpmnNodeType.TASK)
        assert hash(n1) == hash(n2)
        assert len({n1, n2}) == 1

    def test_edge_hashing(self):
        from synamine.models.bpmn import BpmnEdge, BpmnNode

        n1 = BpmnNode(id="n1", name="A", node_type=BpmnNodeType.START_EVENT)
        n2 = BpmnNode(id="n2", name="B", node_type=BpmnNodeType.TASK)
        e1 = BpmnEdge(id="e1", source=n1, target=n2)
        e2 = BpmnEdge(id="e1", source=n1, target=n2)
        assert hash(e1) == hash(e2)
        assert len({e1, e2}) == 1

    def test_gateway_types(self):
        g = BpmnGraph(name="test")
        xor = g.add_node("g1", "XOR", BpmnNodeType.EXCLUSIVE_GATEWAY)
        par = g.add_node("g2", "AND", BpmnNodeType.PARALLEL_GATEWAY)
        inc = g.add_node("g3", "OR", BpmnNodeType.INCLUSIVE_GATEWAY)
        assert xor.node_type == BpmnNodeType.EXCLUSIVE_GATEWAY
        assert par.node_type == BpmnNodeType.PARALLEL_GATEWAY
        assert inc.node_type == BpmnNodeType.INCLUSIVE_GATEWAY
