# Synamine-Core: Ralph Loop Development Prompt

You are iteratively building **synamine-core**, an AI-powered process mining library for Python.

## Rules

1. Read `SOP.md` for the full architecture specification -- it is the source of truth.
2. Check what already exists: read `src/synamine/__init__.py`, run `uv run pytest` to see current state.
3. Identify which iteration to work on next (see below).
4. Implement ONLY that iteration. Do not skip ahead.
5. Write/update tests for everything you implement. Tests are mandatory.
6. After implementation, run `uv run pytest -x -v` and `uv run ruff check src/ tests/` -- fix any failures.
7. Commit your work with a descriptive message after all tests pass.
8. If ALL iterations are complete and all tests pass, output `<promise>ALL PHASES COMPLETE</promise>`.

## How to Determine Current Iteration

Check what exists and what tests pass. The iterations are sequential -- find the first one that is NOT fully done (missing files, failing tests, or incomplete implementation).

---

## Iteration 1: Project Scaffolding

**Implement:**
- `pyproject.toml` (as specified in SOP Section 8)
- Full directory tree with `__init__.py` files for all packages
- `src/synamine/_version.py` with `__version__ = "0.1.0"`
- `src/synamine/__init__.py` exporting only `__version__` for now
- `src/synamine/py.typed` marker file
- `src/synamine/utils/constants.py` with standard column names
- `.pre-commit-config.yaml`
- `.github/workflows/ci.yml`

**Tests in `tests/test_version.py`:**
```python
def test_version_exists():
    from synamine import __version__
    assert __version__ == "0.1.0"

def test_version_is_string():
    from synamine import __version__
    assert isinstance(__version__, str)
```

**Tests in `tests/test_constants.py`:**
```python
from synamine.utils.constants import DEFAULT_CASE_ID, DEFAULT_ACTIVITY, DEFAULT_TIMESTAMP

def test_default_column_names():
    assert DEFAULT_CASE_ID == "case_id"
    assert DEFAULT_ACTIVITY == "activity"
    assert DEFAULT_TIMESTAMP == "timestamp"
```

**Pass criteria:** `uv run pytest tests/test_version.py tests/test_constants.py -v` passes. `uv run ruff check src/` passes.

---

## Iteration 2: EventLog Model

**Implement:**
- `src/synamine/models/log.py` -- `EventLogSchema`, `Event`, `Trace`, `EventLog` (SOP Section 4.3)
- `src/synamine/models/__init__.py` re-exporting model classes
- Update `src/synamine/__init__.py` to export `EventLog`, `EventLogSchema`, `Trace`, `Event`
- `tests/conftest.py` with `sample_df` and `sample_log` fixtures

**Tests in `tests/models/test_log.py`:**
```python
import pandas as pd
import pytest
from synamine.models.log import EventLog, EventLogSchema, Event, Trace

class TestEventLogSchema:
    def test_default_schema(self):
        schema = EventLogSchema()
        assert schema.case_id == "case_id"
        assert schema.activity == "activity"
        assert schema.timestamp == "timestamp"

    def test_custom_schema(self):
        schema = EventLogSchema(case_id="order_id", activity="step", timestamp="ts")
        assert schema.case_id == "order_id"

class TestEvent:
    def test_event_creation(self):
        from datetime import datetime
        e = Event(activity="A", timestamp=datetime(2024, 1, 1))
        assert e.activity == "A"

    def test_event_is_frozen(self):
        from datetime import datetime
        e = Event(activity="A", timestamp=datetime(2024, 1, 1))
        with pytest.raises(AttributeError):
            e.activity = "B"

class TestTrace:
    def test_trace_activities(self):
        from datetime import datetime
        events = (
            Event(activity="A", timestamp=datetime(2024, 1, 1, 10)),
            Event(activity="B", timestamp=datetime(2024, 1, 1, 11)),
            Event(activity="C", timestamp=datetime(2024, 1, 1, 12)),
        )
        trace = Trace(case_id="1", events=events)
        assert trace.activities == ("A", "B", "C")
        assert len(trace) == 3

    def test_trace_duration(self):
        from datetime import datetime
        events = (
            Event(activity="A", timestamp=datetime(2024, 1, 1, 10, 0)),
            Event(activity="B", timestamp=datetime(2024, 1, 1, 11, 0)),
        )
        trace = Trace(case_id="1", events=events)
        assert trace.duration == 3600.0

class TestEventLog:
    def test_create_from_dataframe(self, sample_df):
        log = EventLog(sample_df, EventLogSchema())
        assert log.num_cases == 2
        assert log.num_events == 7

    def test_missing_column_raises(self):
        df = pd.DataFrame({"x": [1], "y": [2]})
        with pytest.raises(ValueError, match="Missing required columns"):
            EventLog(df, EventLogSchema())

    def test_activities_property(self, sample_df):
        log = EventLog(sample_df, EventLogSchema())
        assert set(log.activities) == {"A", "B", "C", "D"}

    def test_iteration_yields_traces(self, sample_df):
        log = EventLog(sample_df, EventLogSchema())
        traces = list(log)
        assert len(traces) == 2
        assert all(isinstance(t, Trace) for t in traces)

    def test_len_returns_case_count(self, sample_df):
        log = EventLog(sample_df, EventLogSchema())
        assert len(log) == 2

    def test_to_dataframe_returns_copy(self, sample_df):
        log = EventLog(sample_df, EventLogSchema())
        df = log.to_dataframe()
        df.drop(df.index, inplace=True)
        assert log.num_events == 7

    def test_repr(self, sample_df):
        log = EventLog(sample_df, EventLogSchema())
        r = repr(log)
        assert "cases=2" in r
        assert "events=7" in r

    def test_timestamp_auto_parsing(self):
        df = pd.DataFrame({
            "case_id": ["1", "1"],
            "activity": ["A", "B"],
            "timestamp": ["2024-01-01 10:00", "2024-01-01 11:00"],
        })
        log = EventLog(df, EventLogSchema())
        assert pd.api.types.is_datetime64_any_dtype(log.df["timestamp"])
```

**Pass criteria:** `uv run pytest tests/models/test_log.py -v` -- all pass.

---

## Iteration 3: CSV Import/Export

**Implement:**
- `src/synamine/io/csv/importer.py` -- `import_csv(path, schema=None, **pandas_kwargs) -> EventLog`
- `src/synamine/io/csv/exporter.py` -- `export_csv(log, path)`
- `src/synamine/read.py` -- high-level `read_csv()` function
- `src/synamine/write.py` -- high-level `write_csv()` function
- Update `src/synamine/__init__.py` to export `read_csv`, `write_csv`
- Create `tests/data/running_example.csv` -- a small realistic process log (at least 3 variants, 5+ activities, 10+ cases)

**Tests in `tests/io/test_csv.py`:**
```python
import tempfile
from pathlib import Path
import pandas as pd
import synamine
from synamine.models.log import EventLog, EventLogSchema

DATA_DIR = Path(__file__).parent.parent / "data"

class TestCsvImport:
    def test_read_csv_default_columns(self):
        log = synamine.read_csv(DATA_DIR / "running_example.csv")
        assert isinstance(log, EventLog)
        assert log.num_cases > 0
        assert log.num_events > 0

    def test_read_csv_custom_columns(self):
        df = pd.DataFrame({
            "order_id": ["1", "1", "2", "2"],
            "step": ["A", "B", "A", "C"],
            "ts": ["2024-01-01 10:00", "2024-01-01 11:00",
                    "2024-01-02 10:00", "2024-01-02 11:00"],
        })
        with tempfile.NamedTemporaryFile(suffix=".csv", delete=False) as f:
            df.to_csv(f.name, index=False)
            log = synamine.read_csv(f.name, case_id="order_id",
                                     activity="step", timestamp="ts")
        assert log.num_cases == 2
        assert log.schema.case_id == "order_id"

    def test_read_csv_preserves_extra_columns(self):
        df = pd.DataFrame({
            "case_id": ["1", "1"], "activity": ["A", "B"],
            "timestamp": ["2024-01-01 10:00", "2024-01-01 11:00"],
            "resource": ["Alice", "Bob"],
        })
        with tempfile.NamedTemporaryFile(suffix=".csv", delete=False) as f:
            df.to_csv(f.name, index=False)
            log = synamine.read_csv(f.name)
        assert "resource" in log.df.columns

class TestCsvExport:
    def test_write_read_roundtrip(self, sample_log):
        with tempfile.NamedTemporaryFile(suffix=".csv", delete=False) as f:
            synamine.write_csv(sample_log, f.name)
            log2 = synamine.read_csv(f.name)
        assert log2.num_cases == sample_log.num_cases
        assert log2.num_events == sample_log.num_events
        assert set(log2.activities) == set(sample_log.activities)
```

**Pass criteria:** `uv run pytest tests/io/test_csv.py -v` -- all pass.

---

## Iteration 4: XES Import/Export

**Implement:**
- `src/synamine/io/xes/importer.py` -- `import_xes(path, schema=None) -> EventLog` (parse XES XML using lxml/ElementTree)
- `src/synamine/io/xes/exporter.py` -- `export_xes(log, path)` (write valid XES XML)
- `src/synamine/io/xes/__init__.py`
- Update `src/synamine/read.py` -- add high-level `read_xes()` function
- Update `src/synamine/write.py` -- add high-level `write_xes()` function
- Update `src/synamine/__init__.py` to export `read_xes`, `write_xes`
- Create `tests/data/running_example.xes` -- a small XES file matching the CSV running example (IEEE XES standard format)

**Tests in `tests/io/test_xes.py`:**
```python
import tempfile
from pathlib import Path
import pandas as pd
import synamine
from synamine.models.log import EventLog, EventLogSchema

DATA_DIR = Path(__file__).parent.parent / "data"

class TestXesImport:
    def test_read_xes_returns_event_log(self):
        log = synamine.read_xes(DATA_DIR / "running_example.xes")
        assert isinstance(log, EventLog)
        assert log.num_cases > 0
        assert log.num_events > 0

    def test_read_xes_parses_activities(self):
        log = synamine.read_xes(DATA_DIR / "running_example.xes")
        assert len(log.activities) > 0

    def test_read_xes_parses_timestamps(self):
        log = synamine.read_xes(DATA_DIR / "running_example.xes")
        assert pd.api.types.is_datetime64_any_dtype(log.df["timestamp"])

    def test_read_xes_parses_case_ids(self):
        log = synamine.read_xes(DATA_DIR / "running_example.xes")
        assert log.num_cases >= 2

    def test_read_xes_preserves_extra_attributes(self):
        log = synamine.read_xes(DATA_DIR / "running_example.xes")
        # XES files commonly have resource attributes
        # At minimum, core columns must exist
        assert "case_id" in log.df.columns
        assert "activity" in log.df.columns
        assert "timestamp" in log.df.columns

class TestXesExport:
    def test_write_read_roundtrip(self):
        log = synamine.read_xes(DATA_DIR / "running_example.xes")
        with tempfile.NamedTemporaryFile(suffix=".xes", delete=False) as f:
            synamine.write_xes(log, f.name)
            log2 = synamine.read_xes(f.name)
        assert log2.num_cases == log.num_cases
        assert log2.num_events == log.num_events
        assert set(log2.activities) == set(log.activities)

    def test_exported_xes_is_valid_xml(self):
        log = synamine.read_xes(DATA_DIR / "running_example.xes")
        with tempfile.NamedTemporaryFile(suffix=".xes", delete=False) as f:
            synamine.write_xes(log, f.name)
            content = Path(f.name).read_text()
        assert '<?xml' in content or '<log' in content

    def test_csv_to_xes_roundtrip(self):
        log_csv = synamine.read_csv(DATA_DIR / "running_example.csv")
        with tempfile.NamedTemporaryFile(suffix=".xes", delete=False) as f:
            synamine.write_xes(log_csv, f.name)
            log_xes = synamine.read_xes(f.name)
        assert log_xes.num_cases == log_csv.num_cases
        assert set(log_xes.activities) == set(log_csv.activities)
```

**Pass criteria:** `uv run pytest tests/io/test_xes.py -v` -- all pass.

---

## Iteration 5: DFG Model

**Implement:**
- `src/synamine/models/dfg.py` -- `DirectlyFollowsGraph` (SOP Section 4.7)
- Update `src/synamine/models/__init__.py` and `src/synamine/__init__.py` exports

**Tests in `tests/models/test_dfg.py`:**
```python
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

    def test_activities(self):
        dfg = DirectlyFollowsGraph()
        dfg.add_edge("A", "B")
        dfg.add_edge("B", "C")
        assert dfg.activities == {"A", "B", "C"}

    def test_successors(self):
        dfg = DirectlyFollowsGraph()
        dfg.add_edge("A", "B", 3)
        dfg.add_edge("A", "C", 2)
        assert dfg.get_successors("A") == {"B": 3, "C": 2}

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

    def test_model_type(self):
        assert DirectlyFollowsGraph().model_type == "dfg"

    def test_to_dict(self):
        dfg = DirectlyFollowsGraph()
        dfg.add_edge("A", "B", 5)
        dfg.start_activities = {"A": 5}
        d = dfg.to_dict()
        assert "A->B" in d["edges"]
        assert d["start_activities"]["A"] == 5
```

**Pass criteria:** `uv run pytest tests/models/test_dfg.py -v` -- all pass.

---

## Iteration 6: VariantTrie Model

**Implement:**
- `src/synamine/models/variant_trie.py` -- `VariantTrieNode`, `VariantTrie` (SOP Section 4.8)
- Update `src/synamine/models/__init__.py` and `src/synamine/__init__.py` exports

**Tests in `tests/models/test_variant_trie.py`:**
```python
import pandas as pd
from synamine.models.variant_trie import VariantTrie, VariantTrieNode
from synamine.models.log import EventLog, EventLogSchema

class TestVariantTrieNode:
    def test_root_node(self):
        n = VariantTrieNode()
        assert n.is_root
        assert n.is_leaf

    def test_branching_detection(self):
        root = VariantTrieNode()
        root.children["A"] = VariantTrieNode(activity="A")
        root.children["B"] = VariantTrieNode(activity="B")
        assert root.is_branching

class TestVariantTrie:
    def _make_log(self) -> EventLog:
        df = pd.DataFrame({
            "case_id": ["1","1","1", "2","2","2", "3","3","3", "4","4","4"],
            "activity": ["A","B","C", "A","B","C", "A","B","D", "A","C","D"],
            "timestamp": pd.to_datetime([
                "2024-01-01 10:00","2024-01-01 11:00","2024-01-01 12:00",
                "2024-01-02 10:00","2024-01-02 11:00","2024-01-02 12:00",
                "2024-01-03 10:00","2024-01-03 11:00","2024-01-03 12:00",
                "2024-01-04 10:00","2024-01-04 11:00","2024-01-04 12:00",
            ]),
        })
        return EventLog(df, EventLogSchema())

    def test_from_log_counts(self):
        trie = VariantTrie.from_log(self._make_log())
        assert trie.num_traces == 4
        assert trie.num_variants == 3

    def test_root_count(self):
        trie = VariantTrie.from_log(self._make_log())
        assert trie.root.count == 4

    def test_variants_sorted_by_count(self):
        trie = VariantTrie.from_log(self._make_log())
        variants = list(trie.variants())
        assert variants[0] == (("A", "B", "C"), 2)
        assert len(variants) == 3

    def test_max_depth(self):
        trie = VariantTrie.from_log(self._make_log())
        assert trie.max_depth == 3

    def test_prune(self):
        trie = VariantTrie.from_log(self._make_log())
        pruned = trie.prune(min_count=2)
        assert pruned.num_variants == 1
        assert pruned.num_traces == 2

    def test_leaves(self):
        trie = VariantTrie.from_log(self._make_log())
        assert len(list(trie.leaves())) == 3

    def test_branches(self):
        trie = VariantTrie.from_log(self._make_log())
        assert len(list(trie.branches())) >= 1

    def test_frequency(self):
        trie = VariantTrie.from_log(self._make_log())
        a_node = trie.root.children["A"]
        assert a_node.frequency == 1.0

    def test_model_type(self):
        assert VariantTrie().model_type == "variant_trie"

    def test_to_dict(self):
        trie = VariantTrie.from_log(self._make_log())
        d = trie.to_dict()
        assert d["activity"] is None
        assert d["count"] == 4
        assert "children" in d
```

**Pass criteria:** `uv run pytest tests/models/test_variant_trie.py -v` -- all pass.

---

## Iteration 7: PetriNet Model

**Implement:**
- `src/synamine/models/petri_net.py` -- `Place`, `Transition`, `Arc`, `ArcDirection`, `Marking`, `PetriNet` (SOP Section 4.4)
- Update `src/synamine/models/__init__.py` and `src/synamine/__init__.py` exports

**Tests in `tests/models/test_petri_net.py`:**
```python
from synamine.models.petri_net import PetriNet, Place, Transition, Arc, Marking, ArcDirection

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

    def test_add_arc(self):
        net = PetriNet(name="test")
        p = net.add_place("p1")
        t = net.add_transition("t1", label="A")
        arc = net.add_arc(p, t)
        assert arc in net.arcs
        assert arc.direction == ArcDirection.PLACE_TO_TRANSITION

    def test_preset_postset(self):
        net = PetriNet(name="test")
        p1 = net.add_place("p1")
        t = net.add_transition("t1", label="A")
        p2 = net.add_place("p2")
        net.add_arc(p1, t)
        net.add_arc(t, p2)
        assert p1 in net.preset(t)
        assert p2 in net.postset(t)

    def test_marking(self):
        p = Place(name="p1")
        m = Marking(tokens={p: 2})
        assert m[p] == 2
        assert p in m

    def test_place_hashing(self):
        p1 = Place(name="p1")
        p2 = Place(name="p1")
        assert p1 == p2
        assert hash(p1) == hash(p2)
        assert len({p1, p2}) == 1

    def test_to_dict(self):
        net = PetriNet(name="test")
        net.add_place("p1")
        net.add_transition("t1", label="A")
        d = net.to_dict()
        assert d["name"] == "test"
        assert "places" in d
```

**Pass criteria:** `uv run pytest tests/models/test_petri_net.py -v` -- all pass.

---

## Iteration 8: ProcessTree + BPMN Models

**Implement:**
- `src/synamine/models/process_tree.py` -- `Operator`, `ProcessTree` (SOP Section 4.5)
- `src/synamine/models/bpmn.py` -- `BpmnNodeType`, `BpmnNode`, `BpmnEdge`, `BpmnGraph` (SOP Section 4.6)
- Update `src/synamine/models/__init__.py` and `src/synamine/__init__.py` exports

**Tests in `tests/models/test_process_tree.py`:**
```python
from synamine.models.process_tree import ProcessTree, Operator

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

    def test_repr(self):
        root = ProcessTree(operator=Operator.SEQUENCE)
        root.add_child(ProcessTree(label="A"))
        root.add_child(ProcessTree(label="B"))
        assert "->" in repr(root)

    def test_to_dict(self):
        root = ProcessTree(operator=Operator.XOR)
        root.add_child(ProcessTree(label="A"))
        d = root.to_dict()
        assert d["operator"] == "X"
        assert len(d["children"]) == 1

    def test_operator_values(self):
        assert str(Operator.SEQUENCE) == "->"
        assert str(Operator.PARALLEL) == "+"
        assert str(Operator.LOOP) == "*"
```

**Tests in `tests/models/test_bpmn.py`:**
```python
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

    def test_model_type(self):
        assert BpmnGraph().model_type == "bpmn"

    def test_to_dict(self):
        g = BpmnGraph(name="test")
        g.add_node("n1", "Start", BpmnNodeType.START_EVENT)
        d = g.to_dict()
        assert d["name"] == "test"
        assert len(d["nodes"]) == 1
```

**Pass criteria:** `uv run pytest tests/models/test_process_tree.py tests/models/test_bpmn.py -v` -- all pass.

---

## Iteration 9: DFG Discovery Algorithm

**Implement:**
- `src/synamine/algo/discovery/_base.py` -- `DiscoveryConfig` base dataclass
- `src/synamine/algo/discovery/dfg/_config.py` -- `DfgConfig`
- `src/synamine/algo/discovery/dfg/_algorithm.py` -- DFG construction from EventLog
- `src/synamine/algo/discovery/dfg/__init__.py` -- `apply()` entry point
- `src/synamine/discover.py` -- high-level `discover_dfg()`, `discover_variant_trie()`
- Update `src/synamine/__init__.py` to export `discover_dfg`, `discover_variant_trie`

**Tests in `tests/algo/discovery/test_dfg_discovery.py`:**
```python
import pandas as pd
import synamine
from synamine.models.log import EventLog, EventLogSchema
from synamine.models.dfg import DirectlyFollowsGraph

def _make_log() -> EventLog:
    df = pd.DataFrame({
        "case_id": ["1","1","1", "2","2","2", "3","3"],
        "activity": ["A","B","C", "A","B","C", "A","C"],
        "timestamp": pd.to_datetime([
            "2024-01-01 10:00","2024-01-01 11:00","2024-01-01 12:00",
            "2024-01-02 10:00","2024-01-02 11:00","2024-01-02 12:00",
            "2024-01-03 10:00","2024-01-03 11:00",
        ]),
    })
    return EventLog(df, EventLogSchema())

class TestDfgDiscovery:
    def test_returns_dfg(self):
        assert isinstance(synamine.discover_dfg(_make_log()), DirectlyFollowsGraph)

    def test_edges(self):
        dfg = synamine.discover_dfg(_make_log())
        assert dfg.edges[("A", "B")] == 2
        assert dfg.edges[("B", "C")] == 2
        assert dfg.edges[("A", "C")] == 1

    def test_start_activities(self):
        dfg = synamine.discover_dfg(_make_log())
        assert dfg.start_activities["A"] == 3

    def test_end_activities(self):
        dfg = synamine.discover_dfg(_make_log())
        assert dfg.end_activities["C"] == 3

    def test_activities(self):
        dfg = synamine.discover_dfg(_make_log())
        assert dfg.activities == {"A", "B", "C"}
```

**Tests in `tests/test_discover.py`:**
```python
import pandas as pd
import synamine
from synamine.models.log import EventLog, EventLogSchema
from synamine.models.dfg import DirectlyFollowsGraph
from synamine.models.variant_trie import VariantTrie

def _make_log() -> EventLog:
    df = pd.DataFrame({
        "case_id": ["1","1","1", "2","2","2", "3","3","3"],
        "activity": ["A","B","C", "A","B","C", "A","B","D"],
        "timestamp": pd.to_datetime([
            "2024-01-01 10:00","2024-01-01 11:00","2024-01-01 12:00",
            "2024-01-02 10:00","2024-01-02 11:00","2024-01-02 12:00",
            "2024-01-03 10:00","2024-01-03 11:00","2024-01-03 12:00",
        ]),
    })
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
```

**Pass criteria:** `uv run pytest tests/algo/discovery/ tests/test_discover.py -v` -- all pass.

---

## Iteration 10: Statistics

**Implement:**
- `src/synamine/algo/statistics/variants.py` -- `get_variants(log)`
- `src/synamine/algo/statistics/activities.py` -- `get_activities(log)`
- `src/synamine/algo/statistics/start_end.py` -- `get_start_activities(log)`, `get_end_activities(log)`
- `src/synamine/algo/statistics/case_duration.py` -- `get_case_durations(log)`
- `src/synamine/stats.py` -- high-level API wiring
- Update `src/synamine/__init__.py` exports

**Tests in `tests/algo/statistics/test_statistics.py`:**
```python
import pandas as pd
import synamine
from synamine.models.log import EventLog, EventLogSchema

def _make_log() -> EventLog:
    df = pd.DataFrame({
        "case_id": ["1","1","1", "2","2","2", "3","3","3"],
        "activity": ["A","B","C", "A","B","C", "A","B","D"],
        "timestamp": pd.to_datetime([
            "2024-01-01 10:00","2024-01-01 11:00","2024-01-01 12:00",
            "2024-01-02 10:00","2024-01-02 11:00","2024-01-02 12:00",
            "2024-01-03 10:00","2024-01-03 11:00","2024-01-03 12:00",
        ]),
    })
    return EventLog(df, EventLogSchema())

class TestStatistics:
    def test_get_variants(self):
        variants = synamine.get_variants(_make_log())
        assert variants[("A", "B", "C")] == 2
        assert variants[("A", "B", "D")] == 1

    def test_get_activities(self):
        activities = synamine.get_activities(_make_log())
        assert activities["A"] == 3
        assert activities["B"] == 3

    def test_get_start_activities(self):
        assert synamine.get_start_activities(_make_log()) == {"A": 3}

    def test_get_end_activities(self):
        end = synamine.get_end_activities(_make_log())
        assert end["C"] == 2
        assert end["D"] == 1

    def test_get_case_durations(self):
        durations = synamine.get_case_durations(_make_log())
        assert len(durations) == 3
        for duration in durations.values():
            assert duration == 7200.0
```

**Pass criteria:** `uv run pytest tests/algo/statistics/ -v` -- all pass.

---

## Iteration 11: Filtering

**Implement:**
- `src/synamine/algo/filtering/activity.py` -- filter by activity names
- `src/synamine/algo/filtering/temporal.py` -- filter by time range
- `src/synamine/algo/filtering/variant.py` -- filter by variant
- `src/synamine/filter.py` -- high-level `filter_by_activity()`, `filter_by_variant()`, `filter_by_timeframe()`
- Update `src/synamine/__init__.py` exports

**Tests in `tests/algo/filtering/test_activity_filter.py`:**
```python
import pandas as pd
import synamine
from synamine.models.log import EventLog, EventLogSchema

def _make_log() -> EventLog:
    df = pd.DataFrame({
        "case_id": ["1","1","1", "2","2","2"],
        "activity": ["A","B","C", "A","D","C"],
        "timestamp": pd.to_datetime([
            "2024-01-01 10:00","2024-01-01 11:00","2024-01-01 12:00",
            "2024-01-02 10:00","2024-01-02 11:00","2024-01-02 12:00",
        ]),
    })
    return EventLog(df, EventLogSchema())

class TestActivityFilter:
    def test_keeps_cases_with_activity(self):
        filtered = synamine.filter_by_activity(_make_log(), activities=["B"])
        assert filtered.num_cases == 1

    def test_exclude_mode(self):
        filtered = synamine.filter_by_activity(_make_log(), activities=["D"], exclude=True)
        assert filtered.num_cases == 1

    def test_preserves_all_events_in_case(self):
        filtered = synamine.filter_by_activity(_make_log(), activities=["B"])
        assert filtered.num_events == 3
```

**Tests in `tests/algo/filtering/test_temporal_filter.py`:**
```python
from datetime import datetime
import pandas as pd
import synamine
from synamine.models.log import EventLog, EventLogSchema

def _make_log() -> EventLog:
    df = pd.DataFrame({
        "case_id": ["1","1", "2","2", "3","3"],
        "activity": ["A","B", "A","B", "A","B"],
        "timestamp": pd.to_datetime([
            "2024-01-01 10:00","2024-01-01 11:00",
            "2024-01-15 10:00","2024-01-15 11:00",
            "2024-02-01 10:00","2024-02-01 11:00",
        ]),
    })
    return EventLog(df, EventLogSchema())

class TestTemporalFilter:
    def test_filter_by_timeframe(self):
        filtered = synamine.filter_by_timeframe(
            _make_log(), start=datetime(2024, 1, 10), end=datetime(2024, 1, 20))
        assert filtered.num_cases == 1

    def test_filter_start_only(self):
        filtered = synamine.filter_by_timeframe(_make_log(), start=datetime(2024, 1, 10))
        assert filtered.num_cases == 2
```

**Tests in `tests/algo/filtering/test_variant_filter.py`:**
```python
import pandas as pd
import synamine
from synamine.models.log import EventLog, EventLogSchema

def _make_log() -> EventLog:
    df = pd.DataFrame({
        "case_id": ["1","1","1", "2","2","2", "3","3","3", "4","4","4"],
        "activity": ["A","B","C", "A","B","C", "A","B","D", "A","C","D"],
        "timestamp": pd.to_datetime([
            "2024-01-01 10:00","2024-01-01 11:00","2024-01-01 12:00",
            "2024-01-02 10:00","2024-01-02 11:00","2024-01-02 12:00",
            "2024-01-03 10:00","2024-01-03 11:00","2024-01-03 12:00",
            "2024-01-04 10:00","2024-01-04 11:00","2024-01-04 12:00",
        ]),
    })
    return EventLog(df, EventLogSchema())

class TestVariantFilter:
    def test_top_k(self):
        filtered = synamine.filter_by_variant(_make_log(), top_k=1)
        assert filtered.num_cases == 2

    def test_specific_variant(self):
        filtered = synamine.filter_by_variant(_make_log(), variants=[("A", "B", "D")])
        assert filtered.num_cases == 1
```

**Pass criteria:** `uv run pytest tests/algo/filtering/ -v` -- all pass.

---

## Iteration 12: Visualization (Variant Trie Dendrogram + DFG)

**Implement:**
- `src/synamine/visualization/_base.py` -- Visualizer protocol
- `src/synamine/visualization/_common.py` -- shared utilities
- `src/synamine/visualization/variant_trie.py` -- dendrogram rendering (matplotlib)
- `src/synamine/visualization/dfg.py` -- DFG rendering (graphviz)
- `src/synamine/viz.py` -- high-level `view_variant_trie()`, `view_dfg()`, `save_visualization()`
- Update `src/synamine/__init__.py` exports

**Tests in `tests/visualization/test_viz.py`:**
```python
import tempfile
from pathlib import Path
import pandas as pd
import synamine
from synamine.models.log import EventLog, EventLogSchema

def _make_log() -> EventLog:
    df = pd.DataFrame({
        "case_id": ["1","1","1", "2","2","2", "3","3","3"],
        "activity": ["A","B","C", "A","B","C", "A","B","D"],
        "timestamp": pd.to_datetime([
            "2024-01-01 10:00","2024-01-01 11:00","2024-01-01 12:00",
            "2024-01-02 10:00","2024-01-02 11:00","2024-01-02 12:00",
            "2024-01-03 10:00","2024-01-03 11:00","2024-01-03 12:00",
        ]),
    })
    return EventLog(df, EventLogSchema())

class TestVariantTrieViz:
    def test_save_png(self):
        trie = synamine.discover_variant_trie(_make_log())
        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
            synamine.save_visualization(trie, f.name)
            assert Path(f.name).stat().st_size > 0

    def test_save_svg(self):
        trie = synamine.discover_variant_trie(_make_log())
        with tempfile.NamedTemporaryFile(suffix=".svg", delete=False) as f:
            synamine.save_visualization(trie, f.name)
            assert "<svg" in Path(f.name).read_text()

class TestDfgViz:
    def test_save_png(self):
        dfg = synamine.discover_dfg(_make_log())
        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
            synamine.save_visualization(dfg, f.name)
            assert Path(f.name).stat().st_size > 0

    def test_save_svg(self):
        dfg = synamine.discover_dfg(_make_log())
        with tempfile.NamedTemporaryFile(suffix=".svg", delete=False) as f:
            synamine.save_visualization(dfg, f.name)
            content = Path(f.name).read_text()
            assert "<svg" in content or "<?xml" in content
```

**Pass criteria:** `uv run pytest tests/visualization/ -v` -- all pass.

---

## Iteration 13: Integration Tests + Cleanup

**Implement:**
- `tests/test_end_to_end.py` -- full pipeline tests
- Fix any remaining import issues in `src/synamine/__init__.py`
- Ensure `uv run ruff check src/ tests/` is clean
- Ensure `uv run ruff format --check src/ tests/` is clean

**Tests in `tests/test_end_to_end.py`:**
```python
from pathlib import Path
import synamine

DATA_DIR = Path(__file__).parent / "data"

class TestEndToEnd:
    def test_csv_to_dfg(self):
        log = synamine.read_csv(DATA_DIR / "running_example.csv")
        assert log.num_cases > 0
        dfg = synamine.discover_dfg(log)
        assert len(dfg.edges) > 0
        assert len(dfg.start_activities) > 0

    def test_csv_to_variant_trie(self):
        log = synamine.read_csv(DATA_DIR / "running_example.csv")
        trie = synamine.discover_variant_trie(log)
        assert trie.num_variants > 0
        assert all(count > 0 for _, count in trie.variants())

    def test_filter_then_discover(self):
        log = synamine.read_csv(DATA_DIR / "running_example.csv")
        start_acts = synamine.get_start_activities(log)
        first_activity = list(start_acts.keys())[0]
        filtered = synamine.filter_by_activity(log, activities=[first_activity])
        dfg = synamine.discover_dfg(filtered)
        assert len(dfg.edges) > 0

    def test_xes_to_dfg(self):
        log = synamine.read_xes(DATA_DIR / "running_example.xes")
        assert log.num_cases > 0
        dfg = synamine.discover_dfg(log)
        assert len(dfg.edges) > 0

    def test_xes_to_variant_trie(self):
        log = synamine.read_xes(DATA_DIR / "running_example.xes")
        trie = synamine.discover_variant_trie(log)
        assert trie.num_variants > 0

    def test_csv_xes_consistency(self):
        log_csv = synamine.read_csv(DATA_DIR / "running_example.csv")
        log_xes = synamine.read_xes(DATA_DIR / "running_example.xes")
        assert log_csv.num_cases == log_xes.num_cases
        assert set(log_csv.activities) == set(log_xes.activities)

    def test_stats_pipeline(self):
        log = synamine.read_csv(DATA_DIR / "running_example.csv")
        variants = synamine.get_variants(log)
        assert len(variants) > 0
        activities = synamine.get_activities(log)
        assert len(activities) > 0
        durations = synamine.get_case_durations(log)
        assert len(durations) == log.num_cases
```

**Pass criteria:**
- `uv run pytest -v` -- ALL tests pass
- `uv run ruff check src/ tests/` -- clean
- `uv run ruff format --check src/ tests/` -- clean
- Commit with message: `feat: complete core library -- models, IO (CSV+XES), DFG, variant trie, stats, filtering, viz`

---

## Final Check

When ALL 13 iterations are complete:
1. `uv run pytest -v --tb=short` -- every test passes
2. `uv run ruff check src/ tests/` -- clean
3. `uv run ruff format --check src/ tests/` -- clean
4. `python -c "import synamine; print(synamine.__version__)"` -- works
5. Output: `<promise>ALL PHASES COMPLETE</promise>`
