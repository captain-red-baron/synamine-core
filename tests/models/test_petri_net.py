from synamine.models.petri_net import ArcDirection, Marking, PetriNet, Place, Transition


class TestPetriNet:
    def test_add_place(self):
        net = PetriNet(name="test")
        p = net.add_place("p1")
        assert p in net.places
        assert p.name == "p1"

    def test_add_transition(self):
        net = PetriNet(name="test")
        t = net.add_transition("t1", label="A")
        assert t in net.transitions
        assert not t.is_silent

    def test_silent_transition(self):
        assert Transition(name="tau").is_silent

    def test_labeled_transition_not_silent(self):
        assert not Transition(name="t1", label="A").is_silent

    def test_add_arc(self):
        net = PetriNet(name="test")
        p = net.add_place("p1")
        t = net.add_transition("t1", label="A")
        arc = net.add_arc(p, t)
        assert arc in net.arcs
        assert arc.direction == ArcDirection.PLACE_TO_TRANSITION

    def test_arc_transition_to_place(self):
        net = PetriNet(name="test")
        t = net.add_transition("t1", label="A")
        p = net.add_place("p1")
        arc = net.add_arc(t, p)
        assert arc.direction == ArcDirection.TRANSITION_TO_PLACE

    def test_preset_postset(self):
        net = PetriNet(name="test")
        p1 = net.add_place("p1")
        t = net.add_transition("t1", label="A")
        p2 = net.add_place("p2")
        net.add_arc(p1, t)
        net.add_arc(t, p2)
        assert p1 in net.preset(t)
        assert p2 in net.postset(t)

    def test_preset_empty(self):
        net = PetriNet(name="test")
        t = net.add_transition("t1", label="A")
        assert net.preset(t) == set()

    def test_marking(self):
        p = Place(name="p1")
        m = Marking(tokens={p: 2})
        assert m[p] == 2
        assert p in m

    def test_marking_missing_place(self):
        p = Place(name="p1")
        m = Marking()
        assert m[p] == 0
        assert p not in m

    def test_place_hashing(self):
        p1 = Place(name="p1")
        p2 = Place(name="p1")
        assert p1 == p2
        assert hash(p1) == hash(p2)
        assert len({p1, p2}) == 1

    def test_transition_hashing(self):
        t1 = Transition(name="t1", label="A")
        t2 = Transition(name="t1", label="A")
        assert t1 == t2
        assert hash(t1) == hash(t2)

    def test_to_dict(self):
        net = PetriNet(name="test")
        net.add_place("p1")
        net.add_transition("t1", label="A")
        d = net.to_dict()
        assert d["name"] == "test"
        assert "places" in d

    def test_model_type(self):
        assert PetriNet().model_type == "petri_net"

    def test_arc_weight(self):
        net = PetriNet(name="test")
        p = net.add_place("p1")
        t = net.add_transition("t1", label="A")
        arc = net.add_arc(p, t, weight=3)
        assert arc.weight == 3
