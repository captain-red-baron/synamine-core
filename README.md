# synamine

AI-powered process mining for Python. Fully open source, fully flexible, lightning fast.

## Features

- **Event Log Handling** -- Read and write event logs in CSV and XES (IEEE 1849) formats
- **Process Discovery** -- Discover Directly-Follows Graphs (DFG) and Variant Tries from event logs
- **Statistics** -- Extract variants, activities, start/end activities, and case durations
- **Filtering** -- Filter cases by activity, time range, or variant
- **Visualization** -- Render DFGs (Graphviz) and variant trie dendrograms (Matplotlib) with configurable label strategies and percentage modes
- **Process Models** -- Data structures for Petri Nets, BPMN, and Process Trees
- **Typed** -- Full type annotations with `py.typed` marker

## Requirements

- Python 3.12+
- [uv](https://docs.astral.sh/uv/) (recommended) or pip

## Installation

### From source (development)

```bash
git clone https://github.com/synamine/synamine-core.git
cd synamine-core
uv sync
```

### With optional dependencies

```bash
# Visualization (graphviz + matplotlib)
uv sync --extra viz

# Machine learning
uv sync --extra ml

# LLM integration
uv sync --extra llm

# Everything
uv sync --extra all
```

> **Note:** For DFG visualization, you also need the [Graphviz](https://graphviz.org/download/) system binary installed (e.g. `brew install graphviz` on macOS).

### With pip

```bash
pip install -e .            # core only
pip install -e ".[viz]"     # with visualization
pip install -e ".[all]"     # everything
```

## Quick Start

```python
import synamine

# Read an event log
log = synamine.read_csv("events.csv")
# or: log = synamine.read_xes("events.xes")

# Explore statistics
print(f"Cases: {log.num_cases}, Events: {log.num_events}")
print(f"Activities: {log.activities}")

variants = synamine.get_variants(log)
start = synamine.get_start_activities(log)
end = synamine.get_end_activities(log)
durations = synamine.get_case_durations(log)

# Filter
filtered = synamine.filter_by_activity(log, activities=["Approve"])
filtered = synamine.filter_by_variant(log, top_k=5)
filtered = synamine.filter_by_timeframe(log, start=datetime(2024, 1, 1))

# Discover a Directly-Follows Graph
dfg = synamine.discover_dfg(log)

# Discover a Variant Trie
trie = synamine.discover_variant_trie(log)

# Visualize (requires synamine[viz])
synamine.save_visualization(dfg, "dfg.png")
synamine.save_visualization(trie, "trie.svg")

# Prune rare variants and visualize with options
pruned = trie.prune(min_count=5)
synamine.save_visualization(
    pruned, "trie_pruned.png",
    label_strategy="truncate",
    pct_reference="relative",
)
```

## Custom Column Names

By default, synamine expects columns named `case_id`, `activity`, and `timestamp`. You can override this:

```python
log = synamine.read_csv(
    "events.csv",
    case_id="order_id",
    activity="step",
    timestamp="ts",
)
```

## CSV / XES Round-Tripping

```python
# CSV -> XES
log = synamine.read_csv("events.csv")
synamine.write_xes(log, "events.xes")

# XES -> CSV
log = synamine.read_xes("events.xes")
synamine.write_csv(log, "events.csv")
```

## Development

### Setup

```bash
git clone https://github.com/synamine/synamine-core.git
cd synamine-core
uv sync --extra viz       # install all deps including viz
uv run pre-commit install # set up pre-commit hooks
```

### Running Tests

```bash
# Run all tests
uv run pytest

# Verbose output
uv run pytest -v

# Run a specific test file
uv run pytest tests/models/test_log.py

# Run a specific test class or method
uv run pytest tests/models/test_log.py::TestEventLog::test_create_from_dataframe

# Run with coverage
uv run pytest --cov=synamine --cov-report=term-missing

# Skip slow tests
uv run pytest -m "not slow"
```

### Linting & Formatting

```bash
# Check for lint errors
uv run ruff check src/ tests/

# Auto-fix lint errors
uv run ruff check src/ tests/ --fix

# Check formatting
uv run ruff format --check src/ tests/

# Auto-format
uv run ruff format src/ tests/
```

### Type Checking

```bash
uv run mypy src/synamine
```

### Project Structure

```
synamine-core/
├── src/synamine/
│   ├── __init__.py              # Public API
│   ├── _version.py              # Version string
│   ├── read.py                  # read_csv(), read_xes()
│   ├── write.py                 # write_csv(), write_xes()
│   ├── discover.py              # discover_dfg(), discover_variant_trie()
│   ├── stats.py                 # get_variants(), get_activities(), ...
│   ├── filter.py                # filter_by_activity(), filter_by_timeframe(), ...
│   ├── viz.py                   # view_dfg(), save_visualization(), ...
│   ├── models/
│   │   ├── log.py               # EventLog, EventLogSchema, Event, Trace
│   │   ├── dfg.py               # DirectlyFollowsGraph
│   │   ├── variant_trie.py      # VariantTrie, VariantTrieNode
│   │   ├── petri_net.py         # PetriNet, Place, Transition, Marking
│   │   ├── process_tree.py      # ProcessTree, Operator
│   │   └── bpmn.py              # BpmnGraph, BpmnNode, BpmnEdge
│   ├── io/
│   │   ├── csv/                 # CSV importer/exporter
│   │   └── xes/                 # XES importer/exporter
│   ├── algo/
│   │   ├── discovery/dfg/       # DFG discovery algorithm
│   │   ├── statistics/          # Variant, activity, duration stats
│   │   └── filtering/           # Activity, temporal, variant filters
│   └── visualization/
│       ├── dfg.py               # Graphviz-based DFG rendering
│       └── variant_trie.py      # Matplotlib-based dendrogram
├── tests/
│   ├── conftest.py              # Shared fixtures
│   ├── data/                    # running_example.csv, running_example.xes
│   ├── models/                  # Model unit tests
│   ├── io/                      # IO round-trip tests
│   ├── algo/                    # Algorithm tests
│   ├── visualization/           # Visualization tests
│   ├── test_discover.py         # Discovery API tests
│   └── test_end_to_end.py       # Integration tests
├── pyproject.toml               # Project config, deps, tool settings
├── .github/workflows/ci.yml     # CI: lint + test matrix
└── .pre-commit-config.yaml      # Pre-commit hooks
```

## API Reference

### IO

| Function | Description |
|----------|-------------|
| `synamine.read_csv(path, ...)` | Read a CSV file into an EventLog |
| `synamine.read_xes(path)` | Read an XES file into an EventLog |
| `synamine.write_csv(log, path)` | Write an EventLog to CSV |
| `synamine.write_xes(log, path)` | Write an EventLog to XES |

### Discovery

| Function | Description |
|----------|-------------|
| `synamine.discover_dfg(log)` | Discover a Directly-Follows Graph |
| `synamine.discover_variant_trie(log, min_count=1)` | Discover a Variant Trie |

### Statistics

| Function | Description |
|----------|-------------|
| `synamine.get_variants(log)` | Get variant frequencies (`dict[tuple[str,...], int]`) |
| `synamine.get_activities(log)` | Get activity frequencies (`dict[str, int]`) |
| `synamine.get_start_activities(log)` | Get start activity frequencies |
| `synamine.get_end_activities(log)` | Get end activity frequencies |
| `synamine.get_case_durations(log)` | Get case durations in seconds |

### Filtering

| Function | Description |
|----------|-------------|
| `synamine.filter_by_activity(log, activities, exclude=False)` | Filter cases by activity presence |
| `synamine.filter_by_timeframe(log, start=None, end=None)` | Filter cases by time range |
| `synamine.filter_by_variant(log, top_k=None, variants=None)` | Filter cases by variant |

### Visualization

| Function | Description |
|----------|-------------|
| `synamine.save_visualization(model, path, **kwargs)` | Save DFG or VariantTrie to file (.png, .svg, .pdf) |
| `synamine.view_dfg(dfg)` | Open DFG in system viewer |
| `synamine.view_variant_trie(trie, label_strategy, pct_reference)` | Open variant trie dendrogram |

#### Variant Trie Options

Both `save_visualization` (for `VariantTrie` models) and `view_variant_trie` accept these keyword arguments:

**`label_strategy`** -- Controls how node labels are rendered when the tree is dense.

| Value | Behavior |
|-------|----------|
| `"auto"` (default) | Boxes sized to fit the full activity label. Font size scales with tree density. |
| `"truncate"` | Long labels are trimmed with an ellipsis (`...`) to fit a maximum box width. |
| `"hide"` | Nodes with < 5% frequency show only their count (e.g. `(12)`) instead of the activity name. |

**`pct_reference`** -- Controls what the edge percentages are relative to.

| Value | Behavior |
|-------|----------|
| `"absolute"` (default) | Percentage of all traces (root count). "20%" means 20% of all cases pass through this edge. |
| `"relative"` | Percentage of the parent node's count (branching probability). "20%" means 20% of traces reaching the parent continue down this branch. |

**Example:**

```python
trie = synamine.discover_variant_trie(log)

# Default: full labels, absolute percentages
synamine.save_visualization(trie, "trie.png")

# Truncate long labels, show branching probabilities
synamine.save_visualization(
    trie, "trie.png",
    label_strategy="truncate",
    pct_reference="relative",
)

# Hide rare nodes, keep absolute percentages
synamine.save_visualization(trie, "trie.svg", label_strategy="hide")

# Interactive viewer with options
synamine.view_variant_trie(
    trie,
    label_strategy="hide",
    pct_reference="relative",
)
```

#### Variant Trie Pruning

Use `VariantTrie.prune(min_count=N)` to remove low-frequency branches before visualization. The root count is preserved so percentages remain accurate.

```python
trie = synamine.discover_variant_trie(log)
pruned = trie.prune(min_count=10)  # keep only variants with >= 10 traces
synamine.save_visualization(pruned, "trie_pruned.png")
```

## License

MIT
