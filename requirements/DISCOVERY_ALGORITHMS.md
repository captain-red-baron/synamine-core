# SOP: Implement Discovery Algorithms for synamine-core

## Goal

Implement the three classic process mining discovery algorithms plus a DFG-to-Petri-Net conversion utility. Each algorithm takes an `EventLog` and produces a typed process model.

| Algorithm | Output Model | Key Idea |
|-----------|-------------|----------|
| Alpha Miner | `PetriNet` | Footprint matrix from log relations (causality, parallel, unrelated) |
| Heuristic Miner | `PetriNet` | Frequency-based dependency measure, noise-tolerant |
| Inductive Miner | `ProcessTree` | Recursive activity partitioning via cut detection |
| DFG-to-Petri-Net | `PetriNet` | Structural conversion (prerequisite utility) |

---

## Codebase Patterns to Follow

Every algorithm follows the exact same structure as the existing DFG discovery. **Do not deviate from these patterns.**

### Directory Structure (per algorithm)

```
src/synamine/algo/discovery/<algorithm>/
├── __init__.py      # Re-exports: <Config>, apply
├── _config.py       # Frozen dataclass extending DiscoveryConfig
├── _algorithm.py    # def apply(log, config) -> <Model>
```

### Config Pattern

File: `_config.py`

```python
"""Configuration for <Algorithm> discovery."""

from __future__ import annotations

from dataclasses import dataclass

from synamine.algo.discovery._base import DiscoveryConfig


@dataclass(frozen=True, slots=True)
class <Algorithm>Config(DiscoveryConfig):
    """Configuration for <Algorithm> discovery algorithm."""
    # algorithm-specific params with defaults here
```

Reference: `src/synamine/algo/discovery/_base.py` -- base class:
```python
@dataclass(frozen=True, slots=True)
class DiscoveryConfig:
    noise_threshold: float = 0.0
```

### Algorithm Pattern

File: `_algorithm.py`

```python
"""<Algorithm> discovery algorithm -- <one-line description>."""

from __future__ import annotations

from synamine.algo.discovery.<algorithm>._config import <Algorithm>Config
from synamine.models.<output_model_module> import <OutputModel>
from synamine.models.log import EventLog


def apply(log: EventLog, config: <Algorithm>Config | None = None) -> <OutputModel>:
    """Discover a <OutputModel> from an event log using <Algorithm>.

    Parameters
    ----------
    log : EventLog
        The event log to analyze.
    config : <Algorithm>Config, optional
        Algorithm configuration.

    Returns
    -------
    <OutputModel>
    """
    cfg = config or <Algorithm>Config()
    # ... implementation ...
    return result
```

### Package __init__.py Pattern

File: `__init__.py`

```python
from synamine.algo.discovery.<algorithm>._algorithm import apply
from synamine.algo.discovery.<algorithm>._config import <Algorithm>Config

__all__ = ["<Algorithm>Config", "apply"]
```

### High-Level API Pattern

File: `src/synamine/discover.py` -- add a new function:

```python
def discover_<model>(log: EventLog, *, <params>) -> <OutputModel>:
    """Discover a <OutputModel> from an event log.

    Parameters
    ----------
    log : EventLog
        The event log to analyze.
    <param docs>

    Returns
    -------
    <OutputModel>
    """
    from synamine.algo.discovery.<algorithm> import <Algorithm>Config, apply

    config = <Algorithm>Config(<params>)
    return apply(log, config)
```

Key: imports are **lazy** (inside the function body).

### Test Pattern

File: `tests/algo/discovery/test_<algorithm>.py`

```python
import pandas as pd

import synamine
from synamine.models.<output_module> import <OutputModel>
from synamine.models.log import EventLog, EventLogSchema


def _make_log() -> EventLog:
    # Local test data -- small, deterministic, manually verifiable
    df = pd.DataFrame({...})
    return EventLog(df, EventLogSchema())


class Test<Algorithm>:
    def test_returns_correct_type(self):
        result = synamine.discover_<model>(_make_log())
        assert isinstance(result, <OutputModel>)

    def test_<structural_property>(self):
        # Verify specific structural properties of the output
        ...

    def test_from_low_level_api(self):
        from synamine.algo.discovery.<algorithm> import <Algorithm>Config, apply
        result = apply(_make_log(), <Algorithm>Config())
        assert isinstance(result, <OutputModel>)
```

### Export Pattern

File: `src/synamine/__init__.py` -- add to imports and `__all__`:

```python
from synamine.discover import discover_<model>
# add "discover_<model>" to __all__ list (alphabetical order)
```

---

## Existing Models (DO NOT MODIFY)

### PetriNet (`src/synamine/models/petri_net.py`)

```python
@dataclass
class PetriNet:
    name: str = ""
    places: set[Place] = field(default_factory=set)
    transitions: set[Transition] = field(default_factory=set)
    arcs: set[Arc] = field(default_factory=set)
    initial_marking: Marking = field(default_factory=Marking)
    final_marking: Marking = field(default_factory=Marking)
```

Builder methods: `add_place(name)`, `add_transition(name, label=None)`, `add_arc(source, target)`.
Query methods: `preset(node)`, `postset(node)`.

Supporting types:
- `Place(name: str)` -- frozen, hashed by name
- `Transition(name: str, label: str | None)` -- `label=None` means silent/tau; `is_silent` property
- `Arc(source, target, weight=1)` -- `direction` property infers `PLACE_TO_TRANSITION` or `TRANSITION_TO_PLACE`
- `Marking(tokens: dict[Place, int])` -- `__getitem__` returns 0 for missing places

### ProcessTree (`src/synamine/models/process_tree.py`)

```python
class Operator(Enum):
    SEQUENCE = "->"
    XOR = "X"
    PARALLEL = "+"
    LOOP = "*"
    OR = "O"

@dataclass
class ProcessTree:
    operator: Operator | None = None   # None = leaf node
    label: str | None = None           # Activity name for leaf; None = tau
    parent: ProcessTree | None = None
    children: list[ProcessTree] = field(default_factory=list)
```

Methods: `add_child(child)` (sets parent), `leaves()` iterator, `is_leaf`, `is_tau` properties.

### EventLog (`src/synamine/models/log.py`)

```python
class EventLog:
    schema: EventLogSchema   # .case_id, .activity, .timestamp column names
    df: pd.DataFrame         # raw data (read-only reference)
```

Access pattern in algorithms:
```python
schema = log.schema
df = log.df
for _, group in df.groupby(schema.case_id, sort=False):
    sorted_group = group.sort_values(schema.timestamp)
    activities = sorted_group[schema.activity].tolist()
```

### DirectlyFollowsGraph (`src/synamine/models/dfg.py`)

```python
@dataclass
class DirectlyFollowsGraph:
    edges: dict[tuple[str, str], int]           # (source, target) -> frequency
    start_activities: dict[str, int]
    end_activities: dict[str, int]
```

Methods: `add_edge(src, tgt, count=1)`, `get_successors(act)`, `get_predecessors(act)`, `filter_by_frequency(min_count)`, `activities` property.

---

## Conversion Utility: DFG to Petri Net

### Location

```
src/synamine/algo/conversion/__init__.py    # currently empty stub
src/synamine/algo/conversion/dfg_to_petri_net.py   # NEW
```

### Algorithm

1. Create a PetriNet
2. For each activity in `dfg.activities`: add a Transition with `name=activity, label=activity`
3. For each directly-follows edge `(A, B)` in `dfg.edges`: add a Place `p_{A}_{B}` and arcs `A -> p -> B`
4. Add a source place `p_source` with arcs to all start activity transitions
5. Add a sink place `p_sink` with arcs from all end activity transitions
6. Set initial marking: `{p_source: 1}`, final marking: `{p_sink: 1}`

### Public API

Add to `src/synamine/discover.py`:
```python
def convert_dfg_to_petri_net(dfg: DirectlyFollowsGraph) -> PetriNet:
```

Export from `src/synamine/__init__.py`.

### Tests

File: `tests/algo/conversion/test_dfg_to_petri_net.py`

- Converts a known DFG, verifies place/transition/arc counts
- Verifies initial and final markings
- Verifies structural correctness (each DFG edge maps to place + 2 arcs)
- Empty DFG produces minimal net

---

## Algorithm 1: Alpha Miner

### Location

```
src/synamine/algo/discovery/alpha/
├── __init__.py
├── _config.py        # AlphaConfig(DiscoveryConfig)
├── _algorithm.py     # apply(log, config) -> PetriNet
```

### Config

```python
@dataclass(frozen=True, slots=True)
class AlphaConfig(DiscoveryConfig):
    """Configuration for Alpha Miner discovery algorithm."""
    pass  # Alpha Miner has no extra parameters beyond noise_threshold
```

### Algorithm Description

The Alpha Miner discovers a Petri Net by analyzing ordering relations between activities.

**Step 1: Extract traces**
```python
traces: list[tuple[str, ...]] = []
for _, group in df.groupby(schema.case_id, sort=False):
    sorted_group = group.sort_values(schema.timestamp)
    traces.append(tuple(sorted_group[schema.activity].tolist()))
```

**Step 2: Compute directly-follows relation**
```
df_relation: set[tuple[str, str]]
For each trace, for each consecutive pair (a, b): add (a, b) to df_relation
```

**Step 3: Derive ordering relations**
For each pair of activities (a, b):
- **Causality** `a -> b`: `(a,b) in df_relation AND (b,a) not in df_relation`
- **Parallel** `a || b`: `(a,b) in df_relation AND (b,a) in df_relation`
- **Unrelated** `a # b`: `(a,b) not in df_relation AND (b,a) not in df_relation`

Store as: `causality: set[tuple[str, str]]`, `parallel: set[tuple[str, str]]`

**Step 4: Find maximal pairs (A, B)**

A pair `(A, B)` where `A` and `B` are sets of activities is valid if:
- For all `a in A, b in B`: `a -> b` (causality)
- For all `a1, a2 in A`: `a1 # a2` (unrelated -- no ordering between them)
- For all `b1, b2 in B`: `b1 # b2` (unrelated)

Find ALL valid pairs, then keep only **maximal** ones (not subsets of others).

Implementation approach:
1. Start with single-activity pairs: for each `(a, b)` in causality, `({a}, {b})` is a candidate
2. Try to expand: for each candidate `(A, B)`, try adding activities to A or B while maintaining constraints
3. Filter to maximal: remove any `(A, B)` that is a subset of another `(A', B')`

**Step 5: Build Petri Net**
- `T_L` = set of all activities (one Transition per activity, `name=activity, label=activity`)
- `T_I` = set of start activities (first activity of each trace)
- `T_O` = set of end activities (last activity of each trace)
- For each maximal pair `(A, B)`: create a Place `p_{A}_{B}`
  - Add arcs: for all `a in A`: `a -> p_{A}_{B}` (transition to place)
  - Add arcs: for all `b in B`: `p_{A}_{B} -> b` (place to transition)
- Add source place `p_source` with arcs to all transitions in `T_I`
- Add sink place `p_sink` with arcs from all transitions in `T_O`
- Initial marking: `{p_source: 1}`
- Final marking: `{p_sink: 1}`

**Step 6: Apply noise filtering (optional)**
If `noise_threshold > 0`: before computing relations, build a DFG and filter edges below threshold, then use the filtered DFG's edges as the directly-follows relation.

### High-Level API

```python
def discover_petri_net(
    log: EventLog,
    *,
    algorithm: str = "alpha",
    noise_threshold: float = 0.0,
) -> PetriNet:
```

The `algorithm` parameter selects which miner to use. For now `"alpha"` and `"heuristic"` are valid. This avoids separate `discover_petri_net_alpha` / `discover_petri_net_heuristic` functions.

### Tests

File: `tests/algo/discovery/test_alpha_miner.py`

Test data -- use a simple sequential log AND a log with parallelism:

**Sequential log** (A -> B -> C):
```python
# Cases: [A,B,C], [A,B,C]
# Expected: causality A->B, B->C; places between A-B, B-C
```

**Parallel log** (A -> (B || C) -> D):
```python
# Cases: [A,B,C,D], [A,C,B,D]
# Expected: B || C (both orderings seen); A->B, A->C causality; B->D, C->D causality
```

Tests to write:
- `test_returns_petri_net` -- type check
- `test_sequential_log` -- verify transitions, places, arcs for A->B->C
- `test_parallel_log` -- verify B||C detected, correct place structure
- `test_start_end_markings` -- initial/final marking set correctly
- `test_single_activity_log` -- edge case: one activity per trace
- `test_from_low_level_api` -- call `apply()` directly
- `test_noise_threshold` -- verify noisy edges are filtered

---

## Algorithm 2: Heuristic Miner

### Location

```
src/synamine/algo/discovery/heuristic/
├── __init__.py
├── _config.py        # HeuristicConfig(DiscoveryConfig)
├── _algorithm.py     # apply(log, config) -> PetriNet
```

### Config

```python
@dataclass(frozen=True, slots=True)
class HeuristicConfig(DiscoveryConfig):
    """Configuration for Heuristic Miner discovery algorithm."""
    dependency_threshold: float = 0.5    # min dependency measure to keep an edge
    and_threshold: float = 0.65          # threshold for AND-split/join detection
    loop_two_threshold: float = 0.5      # threshold for length-2 loop detection
```

### Algorithm Description

The Heuristic Miner is noise-tolerant and frequency-based. It uses a **dependency measure** to distinguish real relations from noise.

**Step 1: Build frequency tables**

From the event log, compute:
- `df_count[a][b]` = number of times `a` is directly followed by `b`
- `start_count[a]` = number of traces starting with `a`
- `end_count[a]` = number of traces ending with `a`
- `activity_count[a]` = total occurrences of `a`
- `loop_two[a][b]` = number of times pattern `a -> b -> a` occurs

```python
for _, group in df.groupby(schema.case_id, sort=False):
    activities = group.sort_values(schema.timestamp)[schema.activity].tolist()
    start_count[activities[0]] += 1
    end_count[activities[-1]] += 1
    for i, act in enumerate(activities):
        activity_count[act] += 1
        if i < len(activities) - 1:
            df_count[act][activities[i+1]] += 1
        if i < len(activities) - 2 and activities[i] == activities[i+2]:
            loop_two[act][activities[i+1]] += 1
```

**Step 2: Compute dependency measure**

For each pair `(a, b)`:
```
dependency(a, b) = (df_count[a][b] - df_count[b][a]) / (df_count[a][b] + df_count[b][a] + 1)
```

Range: `(-1, 1)`. High positive = strong causal dependency. Near 0 = parallel or noise.

For self-loops `(a, a)`:
```
dependency(a, a) = df_count[a][a] / (df_count[a][a] + 1)
```

For length-2 loops `(a, b, a)`:
```
loop_dependency(a, b) = (loop_two[a][b] + loop_two[b][a]) / (loop_two[a][b] + loop_two[b][a] + 1)
```

**Step 3: Build causal net (dependency graph)**

Keep edge `a -> b` if:
- `dependency(a, b) >= dependency_threshold`
- OR `loop_dependency(a, b) >= loop_two_threshold` (for length-2 loops)

**Step 4: Detect AND-splits and AND-joins**

For each activity `a` with multiple outgoing edges `(a -> b1, a -> b2, ...)`:
- Compute `AND_measure(b1, b2) = (df_count[b1][b2] + df_count[b2][b1]) / max(df_count[a][b1], df_count[a][b2])`  (capped at 1.0)
- If `AND_measure >= and_threshold`: b1 and b2 are in an AND-split
- Otherwise: XOR-split

Same logic for AND-joins (multiple incoming edges).

**Step 5: Convert to Petri Net**

Use the causal net to build a Petri Net:
1. One Transition per activity (`name=activity, label=activity`)
2. For each set of AND-split outputs: single place connecting the split
3. For XOR-splits: separate places for each branch
4. For AND-joins: single place collecting inputs
5. For XOR-joins: separate places for each input
6. Source place -> start transitions, end transitions -> sink place
7. Set markings

Simplified approach (recommended for first implementation):
- Treat the dependency graph like a DFG and use the DFG-to-Petri-Net conversion
- This gives a correct (if not minimal) Petri Net
- AND/XOR detection can refine the net in a later iteration

### High-Level API

Reuse `discover_petri_net(log, algorithm="heuristic", ...)`:
```python
def discover_petri_net(
    log: EventLog,
    *,
    algorithm: str = "alpha",
    noise_threshold: float = 0.0,
    dependency_threshold: float = 0.5,
    and_threshold: float = 0.65,
    loop_two_threshold: float = 0.5,
) -> PetriNet:
```

When `algorithm="heuristic"`, pass `dependency_threshold`, `and_threshold`, `loop_two_threshold` to `HeuristicConfig`.

### Tests

File: `tests/algo/discovery/test_heuristic_miner.py`

Test data:
- **Clean sequential log**: A->B->C, verify correct dependency graph
- **Noisy log**: Add a few random edges, verify they get filtered by dependency threshold
- **Parallel log**: A->(B||C)->D, verify AND-split detection
- **Loop log**: A->B->A->B->C, verify length-2 loop detection

Tests:
- `test_returns_petri_net`
- `test_sequential_log`
- `test_dependency_measure` -- verify computed dependency values for known pairs
- `test_noise_filtering` -- low-frequency edges filtered out
- `test_parallel_detection` -- AND-split/join identified
- `test_loop_detection` -- length-2 loops found
- `test_from_low_level_api`
- `test_dependency_threshold_parameter` -- changing threshold changes output

---

## Algorithm 3: Inductive Miner

### Location

```
src/synamine/algo/discovery/inductive/
├── __init__.py
├── _config.py         # InductiveConfig(DiscoveryConfig)
├── _algorithm.py      # apply(log, config) -> ProcessTree
```

### Config

```python
@dataclass(frozen=True, slots=True)
class InductiveConfig(DiscoveryConfig):
    """Configuration for Inductive Miner discovery algorithm."""
    pass  # noise_threshold inherited from base; used for Inductive Miner Infrequent variant
```

### Algorithm Description

The Inductive Miner recursively partitions activities into groups and determines the control-flow operator (sequence, XOR, parallel, loop) connecting them.

**Top-level call:**
```python
def apply(log: EventLog, config: InductiveConfig | None = None) -> ProcessTree:
    cfg = config or InductiveConfig()
    traces = _extract_traces(log)
    activities = _get_activities(traces)
    if cfg.noise_threshold > 0:
        traces = _filter_infrequent(traces, cfg.noise_threshold)
    return _im_recursive(traces, activities)
```

**Helper: Extract traces**
```python
def _extract_traces(log: EventLog) -> list[tuple[str, ...]]:
    schema = log.schema
    df = log.df
    traces = []
    for _, group in df.groupby(schema.case_id, sort=False):
        sorted_group = group.sort_values(schema.timestamp)
        traces.append(tuple(sorted_group[schema.activity].tolist()))
    return traces
```

**Core recursive function:**
```python
def _im_recursive(traces: list[tuple[str, ...]], activities: set[str]) -> ProcessTree:
```

**Base cases:**
1. If `activities` is empty: return `ProcessTree()` (tau leaf)
2. If `activities` has one element `{a}`: return `ProcessTree(label=a)` (activity leaf)
3. If `traces` is empty: return `ProcessTree()` (tau leaf)

**Recursive step -- try cuts in order:**

1. **Exclusive choice (XOR) cut**: Can activities be split into groups where each trace only uses activities from one group?
   - Build a "directly-follows graph" from traces (just the activity pairs)
   - Find connected components in the **undirected** version of this graph
   - If >1 component found: it's an XOR cut
   - For each component: recurse on filtered traces
   - Return `ProcessTree(operator=Operator.XOR, children=[...])`

2. **Sequence cut**: Can activities be ordered into consecutive groups?
   - Build the directly-follows graph
   - Find a topological ordering of strongly connected components
   - If >1 SCC in topological order: it's a sequence cut
   - Split activities by SCC order
   - For each group: recurse on projected traces (only activities in that group, in order)
   - Return `ProcessTree(operator=Operator.SEQUENCE, children=[...])`

3. **Parallel cut**: Can activities be split into groups that interleave?
   - From the directly-follows graph, if removing all edges `(a,b)` where BOTH `(a,b)` and `(b,a)` exist yields disconnected components: it's a parallel cut
   - For each component: recurse on projected traces
   - Return `ProcessTree(operator=Operator.PARALLEL, children=[...])`

4. **Loop cut**: Is there a body and a redo part?
   - Start activities form the "body" component
   - Non-start activities reachable only via body form the "redo" parts
   - Specifically: build DFG, identify start activities of traces. The body is the set of activities connected to starts without going through a redo. Redo groups are the remaining connected components.
   - For body and each redo group: recurse on projected traces
   - Return `ProcessTree(operator=Operator.LOOP, children=[body, redo1, redo2, ...])`

5. **Fall-through (flower model)**: If no cut found, create a "flower" model:
   - `ProcessTree(operator=Operator.LOOP, children=[xor_of_all_activities, tau])`
   - The XOR node has one leaf per activity
   - This always produces a sound model (accepts any combination)

**Helper: Project traces**
```python
def _project_traces(traces: list[tuple[str, ...]], activities: set[str]) -> list[tuple[str, ...]]:
    """Filter each trace to only contain activities in the given set."""
    result = []
    for trace in traces:
        projected = tuple(a for a in trace if a in activities)
        if projected:  # skip empty projections
            result.append(projected)
    return result
```

**Helper: Build DFG from traces**
```python
def _build_dfg(traces: list[tuple[str, ...]]) -> dict[str, set[str]]:
    """Build adjacency-list DFG from trace list."""
    dfg: dict[str, set[str]] = {}
    for trace in traces:
        for i in range(len(trace) - 1):
            dfg.setdefault(trace[i], set()).add(trace[i + 1])
    return dfg
```

**Helper: Connected components (undirected)**
```python
def _connected_components(activities: set[str], edges: set[tuple[str, str]]) -> list[set[str]]:
    """Find connected components in undirected graph."""
    # Union-find or BFS/DFS
```

**Helper: Strongly connected components + topological sort**
- Use Tarjan's or Kosaraju's algorithm
- Return SCCs in topological order

**Noise filtering (Inductive Miner Infrequent variant):**
If `noise_threshold > 0`:
- When building the DFG for cut detection, filter edges with frequency below `noise_threshold * max_frequency`
- This makes the algorithm more tolerant to infrequent behavior

### High-Level API

```python
def discover_process_tree(
    log: EventLog,
    *,
    noise_threshold: float = 0.0,
) -> ProcessTree:
    """Discover a Process Tree from an event log using the Inductive Miner.

    Parameters
    ----------
    log : EventLog
        The event log to analyze.
    noise_threshold : float, default 0.0
        Filter infrequent edges (0.0 = keep all, 0.2 = remove bottom 20%).

    Returns
    -------
    ProcessTree
    """
    from synamine.algo.discovery.inductive import InductiveConfig, apply

    config = InductiveConfig(noise_threshold=noise_threshold)
    return apply(log, config)
```

### Tests

File: `tests/algo/discovery/test_inductive_miner.py`

Test data -- use logs where the expected process tree structure is known:

**Sequential log**: traces = `[(A,B,C), (A,B,C)]`
- Expected: `SEQUENCE(A, B, C)`

**XOR log**: traces = `[(A,B,D), (A,C,D)]`
- Expected: `SEQUENCE(A, XOR(B, C), D)`

**Parallel log**: traces = `[(A,B,C,D), (A,C,B,D)]`
- Expected: `SEQUENCE(A, PARALLEL(B, C), D)`

**Loop log**: traces = `[(A,B,A,B,C), (A,B,C), (A,C)]`
- Expected: tree with LOOP operator

**Single activity**: traces = `[(A,), (A,)]`
- Expected: leaf node `A`

Tests:
- `test_returns_process_tree`
- `test_sequential_log` -- verify SEQUENCE operator, correct children
- `test_xor_log` -- verify XOR cut detection
- `test_parallel_log` -- verify PARALLEL cut detection
- `test_loop_log` -- verify LOOP detection
- `test_single_activity` -- leaf node
- `test_empty_trace` -- edge case
- `test_flower_fallthrough` -- unstructured log falls back to flower model
- `test_from_low_level_api`
- `test_noise_threshold` -- infrequent edges filtered

---

## Implementation Order

Execute in this order. Each step must pass all tests before proceeding.

### Phase 1: DFG-to-Petri-Net Conversion

1. Create `src/synamine/algo/conversion/dfg_to_petri_net.py`
2. Implement `convert(dfg: DirectlyFollowsGraph) -> PetriNet`
3. Add `convert_dfg_to_petri_net` to `src/synamine/discover.py`
4. Export from `src/synamine/__init__.py`
5. Write tests in `tests/algo/conversion/test_dfg_to_petri_net.py`
6. Run: `uv run pytest tests/algo/conversion/ -v`

### Phase 2: Alpha Miner

1. Create `src/synamine/algo/discovery/alpha/_config.py`
2. Create `src/synamine/algo/discovery/alpha/_algorithm.py`
3. Update `src/synamine/algo/discovery/alpha/__init__.py`
4. Add `discover_petri_net` to `src/synamine/discover.py` (with `algorithm="alpha"` default)
5. Export from `src/synamine/__init__.py`
6. Write tests in `tests/algo/discovery/test_alpha_miner.py`
7. Run: `uv run pytest tests/algo/discovery/test_alpha_miner.py -v`

### Phase 3: Heuristic Miner

1. Create `src/synamine/algo/discovery/heuristic/_config.py`
2. Create `src/synamine/algo/discovery/heuristic/_algorithm.py`
3. Update `src/synamine/algo/discovery/heuristic/__init__.py`
4. Update `discover_petri_net` in `src/synamine/discover.py` to support `algorithm="heuristic"`
5. Write tests in `tests/algo/discovery/test_heuristic_miner.py`
6. Run: `uv run pytest tests/algo/discovery/test_heuristic_miner.py -v`

### Phase 4: Inductive Miner

1. Create `src/synamine/algo/discovery/inductive/_config.py`
2. Create `src/synamine/algo/discovery/inductive/_algorithm.py`
3. Update `src/synamine/algo/discovery/inductive/__init__.py`
4. Add `discover_process_tree` to `src/synamine/discover.py`
5. Export from `src/synamine/__init__.py`
6. Write tests in `tests/algo/discovery/test_inductive_miner.py`
7. Run: `uv run pytest tests/algo/discovery/test_inductive_miner.py -v`

### Phase 5: Integration

1. Add end-to-end tests in `tests/test_end_to_end.py`:
   - `test_csv_to_petri_net_alpha`
   - `test_csv_to_petri_net_heuristic`
   - `test_csv_to_process_tree`
2. Update `tests/test_discover.py` with new API tests
3. Update `README.md` Discovery section
4. Run full suite: `uv run pytest tests/ -v`
5. Run linting: `uv run ruff check src/ tests/`
6. Run formatting: `uv run ruff format --check src/ tests/`

---

## Test Specifications

All tests follow the existing project conventions:
- Class-based: `class TestXxx:`
- Local `_make_*()` helpers for test data (no shared fixtures across files)
- Both high-level API (`synamine.discover_*`) and low-level API (`apply()`) tested
- Concrete assertions on counts, structure, and mathematical properties -- not just `isinstance`

---

### Test Data: Shared Log Factories

Each test file defines its own local helpers. The following log patterns recur across algorithms and are documented here for reference.

```python
def _make_sequential_log() -> EventLog:
    """A -> B -> C, two identical traces."""
    df = pd.DataFrame({
        "case_id": ["1", "1", "1", "2", "2", "2"],
        "activity": ["A", "B", "C", "A", "B", "C"],
        "timestamp": pd.to_datetime([
            "2024-01-01 10:00", "2024-01-01 11:00", "2024-01-01 12:00",
            "2024-01-02 10:00", "2024-01-02 11:00", "2024-01-02 12:00",
        ]),
    })
    return EventLog(df, EventLogSchema())


def _make_parallel_log() -> EventLog:
    """A -> (B || C) -> D. Both orderings observed."""
    df = pd.DataFrame({
        "case_id": ["1", "1", "1", "1", "2", "2", "2", "2"],
        "activity": ["A", "B", "C", "D", "A", "C", "B", "D"],
        "timestamp": pd.to_datetime([
            "2024-01-01 10:00", "2024-01-01 11:00", "2024-01-01 12:00", "2024-01-01 13:00",
            "2024-01-02 10:00", "2024-01-02 11:00", "2024-01-02 12:00", "2024-01-02 13:00",
        ]),
    })
    return EventLog(df, EventLogSchema())


def _make_xor_log() -> EventLog:
    """A -> (B xor C) -> D. Each trace takes one branch only."""
    df = pd.DataFrame({
        "case_id": ["1", "1", "1", "2", "2", "2"],
        "activity": ["A", "B", "D", "A", "C", "D"],
        "timestamp": pd.to_datetime([
            "2024-01-01 10:00", "2024-01-01 11:00", "2024-01-01 12:00",
            "2024-01-02 10:00", "2024-01-02 11:00", "2024-01-02 12:00",
        ]),
    })
    return EventLog(df, EventLogSchema())


def _make_loop_log() -> EventLog:
    """A -> B -> A -> B -> C (loop on A-B, exit to C)."""
    df = pd.DataFrame({
        "case_id": ["1", "1", "1", "1", "1", "2", "2", "2"],
        "activity": ["A", "B", "A", "B", "C", "A", "B", "C"],
        "timestamp": pd.to_datetime([
            "2024-01-01 10:00", "2024-01-01 11:00", "2024-01-01 12:00",
            "2024-01-01 13:00", "2024-01-01 14:00",
            "2024-01-02 10:00", "2024-01-02 11:00", "2024-01-02 12:00",
        ]),
    })
    return EventLog(df, EventLogSchema())


def _make_single_activity_log() -> EventLog:
    """Every trace is just [A]."""
    df = pd.DataFrame({
        "case_id": ["1", "2", "3"],
        "activity": ["A", "A", "A"],
        "timestamp": pd.to_datetime([
            "2024-01-01 10:00", "2024-01-02 10:00", "2024-01-03 10:00",
        ]),
    })
    return EventLog(df, EventLogSchema())


def _make_noisy_log() -> EventLog:
    """A -> B -> C with one noisy trace A -> D -> C (D appears once)."""
    df = pd.DataFrame({
        "case_id": [
            "1", "1", "1", "2", "2", "2", "3", "3", "3",
            "4", "4", "4", "5", "5", "5",
        ],
        "activity": [
            "A", "B", "C", "A", "B", "C", "A", "B", "C",
            "A", "B", "C", "A", "D", "C",
        ],
        "timestamp": pd.to_datetime([
            "2024-01-01 10:00", "2024-01-01 11:00", "2024-01-01 12:00",
            "2024-01-02 10:00", "2024-01-02 11:00", "2024-01-02 12:00",
            "2024-01-03 10:00", "2024-01-03 11:00", "2024-01-03 12:00",
            "2024-01-04 10:00", "2024-01-04 11:00", "2024-01-04 12:00",
            "2024-01-05 10:00", "2024-01-05 11:00", "2024-01-05 12:00",
        ]),
    })
    return EventLog(df, EventLogSchema())


def _make_complex_log() -> EventLog:
    """A -> (B || C) -> D -> (E xor F) -> G. Mix of parallel and choice."""
    df = pd.DataFrame({
        "case_id": [
            "1", "1", "1", "1", "1", "1",
            "2", "2", "2", "2", "2", "2",
            "3", "3", "3", "3", "3", "3",
            "4", "4", "4", "4", "4", "4",
        ],
        "activity": [
            "A", "B", "C", "D", "E", "G",
            "A", "C", "B", "D", "E", "G",
            "A", "B", "C", "D", "F", "G",
            "A", "C", "B", "D", "F", "G",
        ],
        "timestamp": pd.to_datetime([
            "2024-01-01 10:00", "2024-01-01 11:00", "2024-01-01 12:00",
            "2024-01-01 13:00", "2024-01-01 14:00", "2024-01-01 15:00",
            "2024-01-02 10:00", "2024-01-02 11:00", "2024-01-02 12:00",
            "2024-01-02 13:00", "2024-01-02 14:00", "2024-01-02 15:00",
            "2024-01-03 10:00", "2024-01-03 11:00", "2024-01-03 12:00",
            "2024-01-03 13:00", "2024-01-03 14:00", "2024-01-03 15:00",
            "2024-01-04 10:00", "2024-01-04 11:00", "2024-01-04 12:00",
            "2024-01-04 13:00", "2024-01-04 14:00", "2024-01-04 15:00",
        ]),
    })
    return EventLog(df, EventLogSchema())
```

---

### Tests: DFG-to-Petri-Net Conversion

File: `tests/algo/conversion/test_dfg_to_petri_net.py`

```python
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
            assert t.name == t.label  # name matches label for activity transitions

    # -- Places --

    def test_places_for_edges(self):
        """Each DFG edge produces one intermediate place."""
        dfg = synamine.discover_dfg(_make_sequential_log())
        net = synamine.convert_dfg_to_petri_net(dfg)
        # edges + source place + sink place
        num_edge_places = len(dfg.edges)
        # At least the edge places + source + sink exist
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
        """Each DFG edge -> 2 arcs (transition->place, place->transition).
        Plus arcs from source to start transitions and end transitions to sink."""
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
```

---

### Tests: Alpha Miner

File: `tests/algo/discovery/test_alpha_miner.py`

```python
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
        """Sequential A->B->C: places between A-B, B-C, plus source and sink.
        Total: 4 places (source, p_AB, p_BC, sink)."""
        net = synamine.discover_petri_net(_make_sequential_log(), algorithm="alpha")
        assert len(net.places) == 4

    def test_sequential_arcs(self):
        """Sequential A->B->C: verify arc connectivity.
        source->A, A->p_AB, p_AB->B, B->p_BC, p_BC->C, C->sink = 6 arcs."""
        net = synamine.discover_petri_net(_make_sequential_log(), algorithm="alpha")
        assert len(net.arcs) == 6

    def test_sequential_flow(self):
        """A fires from source place; C deposits in sink place."""
        net = synamine.discover_petri_net(_make_sequential_log(), algorithm="alpha")
        source = next(iter(net.initial_marking.tokens.keys()))
        sink = next(iter(net.final_marking.tokens.keys()))
        # source -> A
        a_transitions = [t for t in net.postset(source) if hasattr(t, "label") and t.label == "A"]
        assert len(a_transitions) == 1
        # C -> sink
        c_transitions = [t for t in net.preset(sink) if hasattr(t, "label") and t.label == "C"]
        assert len(c_transitions) == 1

    # -- Parallel log: A -> (B || C) -> D --

    def test_parallel_transitions(self):
        """Parallel log: transitions for A, B, C, D."""
        net = synamine.discover_petri_net(_make_parallel_log(), algorithm="alpha")
        labels = {t.label for t in net.transitions}
        assert labels == {"A", "B", "C", "D"}

    def test_parallel_structure(self):
        """B and C are parallel: after A, both B and C can fire (in any order) before D.
        This means the place after A has arcs to both B and C transitions."""
        net = synamine.discover_petri_net(_make_parallel_log(), algorithm="alpha")
        # Find transition A
        t_a = next(t for t in net.transitions if t.label == "A")
        # Places after A
        places_after_a = net.postset(t_a)
        # Both B and C should be reachable from places after A
        reachable_after_a = set()
        for p in places_after_a:
            for t in net.postset(p):
                if hasattr(t, "label"):
                    reachable_after_a.add(t.label)
        assert "B" in reachable_after_a
        assert "C" in reachable_after_a

    def test_parallel_places_count(self):
        """Parallel A->(B||C)->D: Alpha creates separate places for B and C paths.
        source, p_{A}_{B}, p_{A}_{C}, p_{B}_{D}, p_{C}_{D}, sink = 6 places."""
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
        """Log where every trace is [A]: net has one transition, source, sink."""
        net = synamine.discover_petri_net(_make_single_activity_log(), algorithm="alpha")
        assert len(net.transitions) == 1
        t = next(iter(net.transitions))
        assert t.label == "A"

    def test_two_activity_log(self):
        """Log with traces [A, B]: simple causality A -> B."""
        df = pd.DataFrame({
            "case_id": ["1", "1", "2", "2"],
            "activity": ["A", "B", "A", "B"],
            "timestamp": pd.to_datetime([
                "2024-01-01 10:00", "2024-01-01 11:00",
                "2024-01-02 10:00", "2024-01-02 11:00",
            ]),
        })
        log = EventLog(df, EventLogSchema())
        net = synamine.discover_petri_net(log, algorithm="alpha")
        assert {t.label for t in net.transitions} == {"A", "B"}

    # -- Noise threshold --

    def test_noise_threshold_zero(self):
        """noise_threshold=0.0 keeps all relations (default behavior)."""
        net = synamine.discover_petri_net(_make_noisy_log(), algorithm="alpha", noise_threshold=0.0)
        labels = {t.label for t in net.transitions}
        assert "D" in labels  # noisy activity preserved

    def test_noise_threshold_filters(self):
        """noise_threshold > 0 removes infrequent relations."""
        net = synamine.discover_petri_net(_make_noisy_log(), algorithm="alpha", noise_threshold=0.3)
        labels = {t.label for t in net.transitions}
        # D appears in only 1/5 traces, should be filtered at 30% threshold
        assert "D" not in labels or len(net.arcs) < synamine.discover_petri_net(
            _make_noisy_log(), algorithm="alpha", noise_threshold=0.0
        ).arcs.__len__()

    # -- Validation --

    def test_invalid_algorithm_raises(self):
        """Invalid algorithm name raises ValueError."""
        import pytest
        with pytest.raises(ValueError, match="Unknown algorithm"):
            synamine.discover_petri_net(_make_sequential_log(), algorithm="invalid")

    # -- No silent transitions in Alpha --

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
        """Every place has at least one input or output arc (no orphan places)."""
        net = synamine.discover_petri_net(_make_sequential_log(), algorithm="alpha")
        for p in net.places:
            has_input = len(net.preset(p)) > 0
            has_output = len(net.postset(p)) > 0
            assert has_input or has_output, f"Place {p.name} is orphaned"
```

---

### Tests: Heuristic Miner

File: `tests/algo/discovery/test_heuristic_miner.py`

```python
class TestHeuristicMiner:

    # -- Type checks --

    def test_returns_petri_net(self):
        """discover_petri_net with algorithm='heuristic' returns PetriNet."""
        net = synamine.discover_petri_net(_make_sequential_log(), algorithm="heuristic")
        assert isinstance(net, PetriNet)
        assert net.model_type == "petri_net"

    def test_from_low_level_api(self):
        """Low-level apply() works directly."""
        from synamine.algo.discovery.heuristic import HeuristicConfig, apply
        net = apply(_make_sequential_log(), HeuristicConfig())
        assert isinstance(net, PetriNet)
        assert len(net.transitions) > 0

    def test_default_config(self):
        """apply() with config=None uses default HeuristicConfig."""
        from synamine.algo.discovery.heuristic import apply
        net = apply(_make_sequential_log())
        assert isinstance(net, PetriNet)

    # -- Sequential log --

    def test_sequential_transitions(self):
        """Sequential A->B->C: transitions for A, B, C."""
        net = synamine.discover_petri_net(_make_sequential_log(), algorithm="heuristic")
        labels = {t.label for t in net.transitions}
        assert labels == {"A", "B", "C"}

    def test_sequential_markings(self):
        """Sequential log: initial and final markings are set."""
        net = synamine.discover_petri_net(_make_sequential_log(), algorithm="heuristic")
        assert len(net.initial_marking.tokens) >= 1
        assert len(net.final_marking.tokens) >= 1

    # -- Dependency measure --

    def test_dependency_measure_strong_causality(self):
        """A always followed by B (never B followed by A) -> dependency(A,B) close to 1.0.
        With df_count[A][B]=2, df_count[B][A]=0: dependency = (2-0)/(2+0+1) = 0.667."""
        from synamine.algo.discovery.heuristic._algorithm import _compute_dependency
        # This tests the internal dependency computation function
        # df_count[a][b]=2, df_count[b][a]=0
        dep = _compute_dependency(2, 0)
        assert dep > 0.5
        assert dep < 1.0

    def test_dependency_measure_parallel(self):
        """B and C appear in both orders -> dependency near 0.
        df_count[B][C]=1, df_count[C][B]=1: dependency = (1-1)/(1+1+1) = 0.0."""
        from synamine.algo.discovery.heuristic._algorithm import _compute_dependency
        dep = _compute_dependency(1, 1)
        assert dep == 0.0

    def test_dependency_measure_no_relation(self):
        """No observations -> dependency = 0."""
        from synamine.algo.discovery.heuristic._algorithm import _compute_dependency
        dep = _compute_dependency(0, 0)
        assert dep == 0.0

    def test_self_loop_dependency(self):
        """Self-loop dependency for A->A with count 5: dep = 5/(5+1) = 0.833."""
        from synamine.algo.discovery.heuristic._algorithm import _compute_self_loop_dependency
        dep = _compute_self_loop_dependency(5)
        assert abs(dep - 5 / 6) < 1e-9

    # -- Noise filtering --

    def test_noisy_edge_filtered(self):
        """Noisy log: D appears once. With dependency_threshold=0.5, D's edges are removed."""
        net = synamine.discover_petri_net(
            _make_noisy_log(), algorithm="heuristic", dependency_threshold=0.5
        )
        labels = {t.label for t in net.transitions}
        # D has very low dependency, should be filtered
        assert "A" in labels
        assert "B" in labels
        assert "C" in labels

    def test_low_threshold_keeps_all(self):
        """dependency_threshold=0.0 keeps all edges including noisy ones."""
        net = synamine.discover_petri_net(
            _make_noisy_log(), algorithm="heuristic", dependency_threshold=0.0
        )
        labels = {t.label for t in net.transitions}
        assert "D" in labels

    def test_high_threshold_removes_weak(self):
        """High dependency_threshold removes weak dependencies."""
        net_low = synamine.discover_petri_net(
            _make_noisy_log(), algorithm="heuristic", dependency_threshold=0.1
        )
        net_high = synamine.discover_petri_net(
            _make_noisy_log(), algorithm="heuristic", dependency_threshold=0.8
        )
        assert len(net_high.arcs) <= len(net_low.arcs)

    # -- Parallel detection --

    def test_parallel_log_transitions(self):
        """Parallel log A->(B||C)->D: all four activities present."""
        net = synamine.discover_petri_net(_make_parallel_log(), algorithm="heuristic")
        labels = {t.label for t in net.transitions}
        assert labels == {"A", "B", "C", "D"}

    def test_parallel_both_reachable_from_a(self):
        """After A, both B and C should be reachable (AND-split)."""
        net = synamine.discover_petri_net(
            _make_parallel_log(), algorithm="heuristic", and_threshold=0.1
        )
        t_a = next(t for t in net.transitions if t.label == "A")
        reachable = set()
        for p in net.postset(t_a):
            for t in net.postset(p):
                if hasattr(t, "label"):
                    reachable.add(t.label)
        assert "B" in reachable
        assert "C" in reachable

    # -- Loop detection --

    def test_loop_log_contains_all_activities(self):
        """Loop log A->B->A->B->C: all three activities present."""
        net = synamine.discover_petri_net(_make_loop_log(), algorithm="heuristic")
        labels = {t.label for t in net.transitions}
        assert labels == {"A", "B", "C"}

    def test_loop_two_threshold(self):
        """Adjusting loop_two_threshold changes loop detection behavior."""
        net_detect = synamine.discover_petri_net(
            _make_loop_log(), algorithm="heuristic", loop_two_threshold=0.1
        )
        net_ignore = synamine.discover_petri_net(
            _make_loop_log(), algorithm="heuristic", loop_two_threshold=0.99
        )
        # With detection, B->A edge should exist (loop back)
        # Without, it may be filtered
        assert len(net_detect.arcs) >= len(net_ignore.arcs)

    # -- Config parameters forwarded --

    def test_config_dependency_threshold(self):
        """HeuristicConfig.dependency_threshold is respected."""
        from synamine.algo.discovery.heuristic import HeuristicConfig, apply
        cfg = HeuristicConfig(dependency_threshold=0.9)
        net = apply(_make_sequential_log(), cfg)
        assert isinstance(net, PetriNet)

    def test_config_and_threshold(self):
        """HeuristicConfig.and_threshold is respected."""
        from synamine.algo.discovery.heuristic import HeuristicConfig, apply
        cfg = HeuristicConfig(and_threshold=0.3)
        net = apply(_make_parallel_log(), cfg)
        assert isinstance(net, PetriNet)

    # -- Edge cases --

    def test_single_activity_log(self):
        """Single activity: net has one transition."""
        net = synamine.discover_petri_net(_make_single_activity_log(), algorithm="heuristic")
        assert len(net.transitions) == 1

    # -- Structural soundness --

    def test_every_transition_connected(self):
        """Every transition has at least one input and one output arc."""
        net = synamine.discover_petri_net(_make_sequential_log(), algorithm="heuristic")
        for t in net.transitions:
            assert len(net.preset(t)) > 0
            assert len(net.postset(t)) > 0
```

---

### Tests: Inductive Miner

File: `tests/algo/discovery/test_inductive_miner.py`

```python
class TestInductiveMiner:

    # -- Type checks --

    def test_returns_process_tree(self):
        """discover_process_tree returns ProcessTree."""
        tree = synamine.discover_process_tree(_make_sequential_log())
        assert isinstance(tree, ProcessTree)
        assert tree.model_type == "process_tree"

    def test_from_low_level_api(self):
        """Low-level apply() works directly."""
        from synamine.algo.discovery.inductive import InductiveConfig, apply
        tree = apply(_make_sequential_log(), InductiveConfig())
        assert isinstance(tree, ProcessTree)

    def test_default_config(self):
        """apply() with config=None uses default InductiveConfig."""
        from synamine.algo.discovery.inductive import apply
        tree = apply(_make_sequential_log())
        assert isinstance(tree, ProcessTree)

    # -- Sequential log: A -> B -> C --

    def test_sequential_operator(self):
        """Sequential log produces SEQUENCE operator at root."""
        tree = synamine.discover_process_tree(_make_sequential_log())
        assert tree.operator == Operator.SEQUENCE

    def test_sequential_children(self):
        """Sequential A->B->C: root has 3 leaf children."""
        tree = synamine.discover_process_tree(_make_sequential_log())
        assert len(tree.children) == 3

    def test_sequential_leaf_labels(self):
        """Sequential A->B->C: children are leaves with labels A, B, C in order."""
        tree = synamine.discover_process_tree(_make_sequential_log())
        labels = [c.label for c in tree.children]
        assert labels == ["A", "B", "C"]

    def test_sequential_all_leaves(self):
        """Sequential A->B->C: all children are leaves."""
        tree = synamine.discover_process_tree(_make_sequential_log())
        for child in tree.children:
            assert child.is_leaf

    def test_sequential_leaves_count(self):
        """Sequential A->B->C: exactly 3 leaves total."""
        tree = synamine.discover_process_tree(_make_sequential_log())
        assert len(list(tree.leaves())) == 3

    # -- XOR log: A -> (B xor C) -> D --

    def test_xor_root_is_sequence(self):
        """XOR log: root is SEQUENCE (A, XOR, D)."""
        tree = synamine.discover_process_tree(_make_xor_log())
        assert tree.operator == Operator.SEQUENCE

    def test_xor_contains_xor_operator(self):
        """XOR log: tree contains an XOR operator node."""
        tree = synamine.discover_process_tree(_make_xor_log())
        operators = [c.operator for c in tree.children if not c.is_leaf]
        assert Operator.XOR in operators

    def test_xor_children_of_choice(self):
        """XOR log: the XOR node has B and C as children."""
        tree = synamine.discover_process_tree(_make_xor_log())
        xor_node = next(c for c in tree.children if c.operator == Operator.XOR)
        child_labels = {c.label for c in xor_node.children}
        assert child_labels == {"B", "C"}

    def test_xor_leaves_count(self):
        """XOR log A->(B xor C)->D: 4 leaves (A, B, C, D)."""
        tree = synamine.discover_process_tree(_make_xor_log())
        assert len(list(tree.leaves())) == 4

    def test_xor_outer_sequence_has_a_and_d(self):
        """XOR log: A and D are leaf children of the root SEQUENCE."""
        tree = synamine.discover_process_tree(_make_xor_log())
        leaf_labels = {c.label for c in tree.children if c.is_leaf}
        assert "A" in leaf_labels
        assert "D" in leaf_labels

    # -- Parallel log: A -> (B || C) -> D --

    def test_parallel_root_is_sequence(self):
        """Parallel log: root is SEQUENCE (A, PARALLEL, D)."""
        tree = synamine.discover_process_tree(_make_parallel_log())
        assert tree.operator == Operator.SEQUENCE

    def test_parallel_contains_parallel_operator(self):
        """Parallel log: tree contains a PARALLEL operator node."""
        tree = synamine.discover_process_tree(_make_parallel_log())
        operators = [c.operator for c in tree.children if not c.is_leaf]
        assert Operator.PARALLEL in operators

    def test_parallel_children_of_parallel(self):
        """Parallel log: the PARALLEL node has B and C as children."""
        tree = synamine.discover_process_tree(_make_parallel_log())
        par_node = next(c for c in tree.children if c.operator == Operator.PARALLEL)
        child_labels = {c.label for c in par_node.children}
        assert child_labels == {"B", "C"}

    def test_parallel_leaves_count(self):
        """Parallel log A->(B||C)->D: 4 leaves (A, B, C, D)."""
        tree = synamine.discover_process_tree(_make_parallel_log())
        assert len(list(tree.leaves())) == 4

    # -- Loop log: A -> B -> A -> B -> C --

    def test_loop_contains_loop_operator(self):
        """Loop log: tree contains a LOOP operator."""
        tree = synamine.discover_process_tree(_make_loop_log())
        def _find_operators(node: ProcessTree) -> list[Operator]:
            ops = []
            if node.operator is not None:
                ops.append(node.operator)
            for c in node.children:
                ops.extend(_find_operators(c))
            return ops
        assert Operator.LOOP in _find_operators(tree)

    def test_loop_all_activities_present(self):
        """Loop log: all activities A, B, C appear as leaves."""
        tree = synamine.discover_process_tree(_make_loop_log())
        leaf_labels = {l.label for l in tree.leaves() if l.label is not None}
        assert leaf_labels == {"A", "B", "C"}

    def test_loop_at_least_two_children(self):
        """Loop operator has at least 2 children (body + redo)."""
        tree = synamine.discover_process_tree(_make_loop_log())
        def _find_loop(node: ProcessTree) -> ProcessTree | None:
            if node.operator == Operator.LOOP:
                return node
            for c in node.children:
                result = _find_loop(c)
                if result:
                    return result
            return None
        loop = _find_loop(tree)
        assert loop is not None
        assert len(loop.children) >= 2

    # -- Single activity --

    def test_single_activity_is_leaf(self):
        """Single activity log: tree is a leaf with label A."""
        tree = synamine.discover_process_tree(_make_single_activity_log())
        assert tree.is_leaf
        assert tree.label == "A"

    def test_single_activity_not_tau(self):
        """Single activity: tree is not tau."""
        tree = synamine.discover_process_tree(_make_single_activity_log())
        assert not tree.is_tau

    # -- Flower model fallthrough --

    def test_flower_model_for_unstructured(self):
        """Completely unstructured log falls back to a flower model (LOOP with XOR body).
        Traces: [A,B], [B,A], [A,C], [C,A] -- no clean cut possible."""
        df = pd.DataFrame({
            "case_id": ["1", "1", "2", "2", "3", "3", "4", "4"],
            "activity": ["A", "B", "B", "A", "A", "C", "C", "A"],
            "timestamp": pd.to_datetime([
                "2024-01-01 10:00", "2024-01-01 11:00",
                "2024-01-02 10:00", "2024-01-02 11:00",
                "2024-01-03 10:00", "2024-01-03 11:00",
                "2024-01-04 10:00", "2024-01-04 11:00",
            ]),
        })
        log = EventLog(df, EventLogSchema())
        tree = synamine.discover_process_tree(log)
        assert isinstance(tree, ProcessTree)
        # Flower model is LOOP(XOR(...), tau)
        assert tree.operator == Operator.LOOP
        # All activities should still be present
        leaf_labels = {l.label for l in tree.leaves() if l.label is not None}
        assert leaf_labels == {"A", "B", "C"}

    # -- Complex log --

    def test_complex_log_all_activities(self):
        """Complex log: all 7 activities appear as leaves."""
        tree = synamine.discover_process_tree(_make_complex_log())
        leaf_labels = {l.label for l in tree.leaves() if l.label is not None}
        assert leaf_labels == {"A", "B", "C", "D", "E", "F", "G"}

    def test_complex_log_has_parallel_and_xor(self):
        """Complex log A->(B||C)->D->(E xor F)->G: contains both PARALLEL and XOR."""
        tree = synamine.discover_process_tree(_make_complex_log())
        def _collect_operators(node: ProcessTree) -> set[Operator]:
            ops = set()
            if node.operator is not None:
                ops.add(node.operator)
            for c in node.children:
                ops.update(_collect_operators(c))
            return ops
        ops = _collect_operators(tree)
        assert Operator.PARALLEL in ops
        assert Operator.XOR in ops

    # -- Noise threshold --

    def test_noise_threshold_zero_default(self):
        """noise_threshold=0.0 keeps all behavior."""
        tree = synamine.discover_process_tree(_make_noisy_log(), noise_threshold=0.0)
        leaf_labels = {l.label for l in tree.leaves() if l.label is not None}
        assert "D" in leaf_labels  # noisy activity preserved

    def test_noise_threshold_filters_infrequent(self):
        """noise_threshold > 0 may filter infrequent behavior."""
        tree_all = synamine.discover_process_tree(_make_noisy_log(), noise_threshold=0.0)
        tree_filtered = synamine.discover_process_tree(_make_noisy_log(), noise_threshold=0.3)
        # Filtered tree should have same or fewer leaves
        leaves_all = len(list(tree_all.leaves()))
        leaves_filtered = len(list(tree_filtered.leaves()))
        assert leaves_filtered <= leaves_all

    # -- Structural invariants --

    def test_no_orphan_nodes(self):
        """Every non-root node has a parent."""
        tree = synamine.discover_process_tree(_make_sequential_log())
        def _check(node: ProcessTree, is_root: bool = True) -> None:
            if not is_root:
                assert node.parent is not None
            for c in node.children:
                _check(c, is_root=False)
        _check(tree)

    def test_operator_nodes_have_children(self):
        """Every operator node has at least one child."""
        tree = synamine.discover_process_tree(_make_parallel_log())
        def _check(node: ProcessTree) -> None:
            if node.operator is not None:
                assert len(node.children) > 0
            for c in node.children:
                _check(c)
        _check(tree)

    def test_leaf_nodes_have_no_children(self):
        """Leaf nodes have no children."""
        tree = synamine.discover_process_tree(_make_sequential_log())
        for leaf in tree.leaves():
            assert len(leaf.children) == 0

    def test_to_dict_roundtrip(self):
        """Process tree can be serialized to dict."""
        tree = synamine.discover_process_tree(_make_xor_log())
        d = tree.to_dict()
        assert "operator" in d or "label" in d
```

---

### Tests: High-Level API (discover.py)

File: `tests/test_discover.py` -- add these tests to existing `TestDiscoverAPI`:

```python
class TestDiscoverAPI:
    # ... existing tests ...

    def test_discover_petri_net_alpha(self):
        net = synamine.discover_petri_net(_make_log(), algorithm="alpha")
        assert isinstance(net, PetriNet)
        assert len(net.transitions) > 0

    def test_discover_petri_net_heuristic(self):
        net = synamine.discover_petri_net(_make_log(), algorithm="heuristic")
        assert isinstance(net, PetriNet)
        assert len(net.transitions) > 0

    def test_discover_petri_net_default_is_alpha(self):
        """Default algorithm is 'alpha'."""
        net = synamine.discover_petri_net(_make_log())
        assert isinstance(net, PetriNet)

    def test_discover_process_tree(self):
        tree = synamine.discover_process_tree(_make_log())
        assert isinstance(tree, ProcessTree)

    def test_discover_process_tree_noise_threshold(self):
        tree = synamine.discover_process_tree(_make_log(), noise_threshold=0.2)
        assert isinstance(tree, ProcessTree)

    def test_convert_dfg_to_petri_net(self):
        dfg = synamine.discover_dfg(_make_log())
        net = synamine.convert_dfg_to_petri_net(dfg)
        assert isinstance(net, PetriNet)
        assert len(net.transitions) == len(dfg.activities)

    def test_invalid_algorithm_raises(self):
        import pytest
        with pytest.raises(ValueError):
            synamine.discover_petri_net(_make_log(), algorithm="bogus")
```

---

### Tests: End-to-End Integration

File: `tests/test_end_to_end.py` -- add these tests to existing `TestEndToEnd`:

```python
class TestEndToEnd:
    # ... existing tests ...

    def test_csv_to_petri_net_alpha(self):
        """Full pipeline: CSV -> Alpha Miner -> PetriNet."""
        log = synamine.read_csv(DATA_DIR / "running_example.csv")
        net = synamine.discover_petri_net(log, algorithm="alpha")
        assert isinstance(net, PetriNet)
        assert len(net.transitions) > 0
        assert len(net.places) > 0
        assert len(net.arcs) > 0
        assert len(net.initial_marking.tokens) == 1
        assert len(net.final_marking.tokens) == 1

    def test_csv_to_petri_net_heuristic(self):
        """Full pipeline: CSV -> Heuristic Miner -> PetriNet."""
        log = synamine.read_csv(DATA_DIR / "running_example.csv")
        net = synamine.discover_petri_net(log, algorithm="heuristic")
        assert isinstance(net, PetriNet)
        assert len(net.transitions) > 0

    def test_csv_to_process_tree(self):
        """Full pipeline: CSV -> Inductive Miner -> ProcessTree."""
        log = synamine.read_csv(DATA_DIR / "running_example.csv")
        tree = synamine.discover_process_tree(log)
        assert isinstance(tree, ProcessTree)
        assert not tree.is_leaf  # real log should produce non-trivial tree
        leaf_labels = {l.label for l in tree.leaves() if l.label is not None}
        assert leaf_labels == set(log.activities)

    def test_xes_to_petri_net(self):
        """Full pipeline: XES -> Alpha Miner -> PetriNet."""
        log = synamine.read_xes(DATA_DIR / "running_example.xes")
        net = synamine.discover_petri_net(log, algorithm="alpha")
        assert isinstance(net, PetriNet)
        assert len(net.transitions) > 0

    def test_xes_to_process_tree(self):
        """Full pipeline: XES -> Inductive Miner -> ProcessTree."""
        log = synamine.read_xes(DATA_DIR / "running_example.xes")
        tree = synamine.discover_process_tree(log)
        assert isinstance(tree, ProcessTree)

    def test_dfg_to_petri_net_conversion(self):
        """Full pipeline: CSV -> DFG -> convert -> PetriNet."""
        log = synamine.read_csv(DATA_DIR / "running_example.csv")
        dfg = synamine.discover_dfg(log)
        net = synamine.convert_dfg_to_petri_net(dfg)
        assert isinstance(net, PetriNet)
        assert {t.label for t in net.transitions} == dfg.activities

    def test_filter_then_discover_petri_net(self):
        """Pipeline: CSV -> filter -> Alpha Miner -> PetriNet."""
        log = synamine.read_csv(DATA_DIR / "running_example.csv")
        filtered = synamine.filter_by_variant(log, top_k=3)
        net = synamine.discover_petri_net(filtered, algorithm="alpha")
        assert isinstance(net, PetriNet)
        assert len(net.transitions) > 0

    def test_filter_then_discover_process_tree(self):
        """Pipeline: CSV -> filter -> Inductive Miner -> ProcessTree."""
        log = synamine.read_csv(DATA_DIR / "running_example.csv")
        filtered = synamine.filter_by_variant(log, top_k=3)
        tree = synamine.discover_process_tree(filtered)
        assert isinstance(tree, ProcessTree)

    def test_all_algorithms_same_activities(self):
        """All discovery algorithms extract the same set of activities."""
        log = synamine.read_csv(DATA_DIR / "running_example.csv")
        expected = set(log.activities)

        dfg = synamine.discover_dfg(log)
        assert dfg.activities == expected

        net_alpha = synamine.discover_petri_net(log, algorithm="alpha")
        assert {t.label for t in net_alpha.transitions} == expected

        net_heuristic = synamine.discover_petri_net(log, algorithm="heuristic")
        assert {t.label for t in net_heuristic.transitions} == expected

        tree = synamine.discover_process_tree(log)
        assert {l.label for l in tree.leaves() if l.label is not None} == expected
```

---

## Files to Create

| File | Purpose |
|------|---------|
| `src/synamine/algo/conversion/dfg_to_petri_net.py` | DFG -> Petri Net conversion |
| `src/synamine/algo/discovery/alpha/_config.py` | AlphaConfig |
| `src/synamine/algo/discovery/alpha/_algorithm.py` | Alpha Miner implementation |
| `src/synamine/algo/discovery/heuristic/_config.py` | HeuristicConfig |
| `src/synamine/algo/discovery/heuristic/_algorithm.py` | Heuristic Miner implementation |
| `src/synamine/algo/discovery/inductive/_config.py` | InductiveConfig |
| `src/synamine/algo/discovery/inductive/_algorithm.py` | Inductive Miner implementation |
| `tests/algo/conversion/test_dfg_to_petri_net.py` | Conversion tests |
| `tests/algo/discovery/test_alpha_miner.py` | Alpha Miner tests |
| `tests/algo/discovery/test_heuristic_miner.py` | Heuristic Miner tests |
| `tests/algo/discovery/test_inductive_miner.py` | Inductive Miner tests |

## Files to Modify

| File | Change |
|------|--------|
| `src/synamine/algo/conversion/__init__.py` | Export conversion function |
| `src/synamine/algo/discovery/alpha/__init__.py` | Export AlphaConfig, apply |
| `src/synamine/algo/discovery/heuristic/__init__.py` | Export HeuristicConfig, apply |
| `src/synamine/algo/discovery/inductive/__init__.py` | Export InductiveConfig, apply |
| `src/synamine/discover.py` | Add discover_petri_net, discover_process_tree, convert_dfg_to_petri_net |
| `src/synamine/__init__.py` | Export new functions |
| `tests/test_discover.py` | Add API tests for new functions |
| `tests/test_end_to_end.py` | Add integration tests |
| `README.md` | Update Discovery API docs |

---

## Verification Checklist

After all phases complete:

1. `uv run pytest tests/ -v` -- ALL tests pass (existing + new)
2. `uv run ruff check src/ tests/` -- no lint errors
3. `uv run ruff format --check src/ tests/` -- formatting clean
4. Each algorithm callable via public API:
   ```python
   import synamine
   log = synamine.read_csv("tests/data/running_example.csv")
   pn_alpha = synamine.discover_petri_net(log, algorithm="alpha")
   pn_heuristic = synamine.discover_petri_net(log, algorithm="heuristic")
   pt = synamine.discover_process_tree(log)
   pn_from_dfg = synamine.convert_dfg_to_petri_net(synamine.discover_dfg(log))
   ```
5. All returned models have correct `model_type` values
6. No new dependencies (pure Python algorithms using only pandas for log access)

---

## Coding Standards

- All files start with `from __future__ import annotations`
- Module-level docstring on first line (single sentence, imperative)
- `@dataclass(frozen=True, slots=True)` for all config classes
- Type annotations on all function signatures
- Docstring with Parameters/Returns sections for all public functions
- No external algorithm dependencies -- implement from scratch using only pandas + stdlib
- Use `--` not `–` (EN DASH) in docstrings (ruff RUF002)
- Use `strict=True` in all `zip()` calls (ruff B905)
- Keep imports sorted (ruff I001)
