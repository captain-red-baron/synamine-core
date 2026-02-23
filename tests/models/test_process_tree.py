from synamine.models.process_tree import Operator, ProcessTree


class TestProcessTree:
    def test_leaf_node(self):
        leaf = ProcessTree(label="A")
        assert leaf.is_leaf
        assert not leaf.is_tau

    def test_tau_node(self):
        assert ProcessTree().is_tau

    def test_operator_node(self):
        seq = ProcessTree(operator=Operator.SEQUENCE)
        a = ProcessTree(label="A")
        seq.add_child(a)
        assert not seq.is_leaf
        assert a.parent is seq

    def test_leaves_iterator(self):
        root = ProcessTree(operator=Operator.SEQUENCE)
        root.add_child(ProcessTree(label="A"))
        root.add_child(ProcessTree(label="B"))
        assert len(list(root.leaves())) == 2

    def test_nested_leaves(self):
        root = ProcessTree(operator=Operator.SEQUENCE)
        xor = ProcessTree(operator=Operator.XOR)
        xor.add_child(ProcessTree(label="A"))
        xor.add_child(ProcessTree(label="B"))
        root.add_child(xor)
        root.add_child(ProcessTree(label="C"))
        assert len(list(root.leaves())) == 3

    def test_repr_leaf(self):
        leaf = ProcessTree(label="A")
        assert repr(leaf) == "A"

    def test_repr_tau(self):
        tau = ProcessTree()
        assert repr(tau) == "tau"

    def test_repr_operator(self):
        root = ProcessTree(operator=Operator.SEQUENCE)
        root.add_child(ProcessTree(label="A"))
        root.add_child(ProcessTree(label="B"))
        assert "->" in repr(root)

    def test_to_dict_leaf(self):
        leaf = ProcessTree(label="A")
        d = leaf.to_dict()
        assert d == {"label": "A"}

    def test_to_dict_operator(self):
        root = ProcessTree(operator=Operator.XOR)
        root.add_child(ProcessTree(label="A"))
        d = root.to_dict()
        assert d["operator"] == "X"
        assert len(d["children"]) == 1

    def test_operator_values(self):
        assert str(Operator.SEQUENCE) == "->"
        assert str(Operator.PARALLEL) == "+"
        assert str(Operator.LOOP) == "*"
        assert str(Operator.XOR) == "X"
        assert str(Operator.OR) == "O"

    def test_model_type(self):
        assert ProcessTree().model_type == "process_tree"
