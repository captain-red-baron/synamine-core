# Synamine-Core: Architecture & Implementation SOP

> Standard Operating Procedure for building synamine-core, an AI-powered process mining library for Python.

---

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [Technical Decisions](#2-technical-decisions)
3. [Directory Structure](#3-directory-structure)
4. [Core Data Models](#4-core-data-models)
5. [Algorithm Architecture](#5-algorithm-architecture)
6. [Public API Design](#6-public-api-design)
7. [Test Structure](#7-test-structure)
8. [pyproject.toml Configuration](#8-pyprojecttoml-configuration)
9. [CI/CD Setup](#9-cicd-setup)
10. [Phased Implementation Roadmap](#10-phased-implementation-roadmap)

---

## 1. Project Overview

**synamine-core** is a fully open-source Python process mining and analytics library with built-in AI/ML and LLM features.

| Field | Value |
|---|---|
| Package name | `synamine` (`import synamine`) |
| Repository | `synamine-core` |
| License | MIT |
| Python | 3.12+ |
| Build tool | uv + hatchling |
| Author | Marcel Mueller, Bono Sterling |

### Goals

- Cover all process mining fundamentals (discovery, conformance, performance)
- AI-native: ML (clustering, prediction, anomaly detection) + LLM (natural language querying, analysis)
- Modern Python: full type annotations, protocols, dataclasses, `match` statements
- Developer experience: clean two-layer API, typed configs, excellent documentation
- Production-grade: comprehensive tests, CI/CD, benchmarks
- **Distributable via package managers**: must be installable via `pip install synamine` and `uv add synamine` from PyPI. The release workflow publishes to PyPI on every tagged version using trusted publishing.

### Installation (End State)

```bash
# pip
pip install synamine            # core only
pip install synamine[viz]       # with visualization
pip install synamine[ml]        # with ML features
pip install synamine[llm]       # with LLM integration
pip install synamine[all]       # everything

# uv
uv add synamine                 # core only
uv add synamine --extra viz     # with visualization
uv add synamine --extra all     # everything
```

### Research Basis

Architecture informed by analysis of:
- **pm4py** (github.com/pm4py/pm4py-core) -- the dominant Python process mining library
- **Cortado / cortado-core** -- interactive/incremental process discovery
- **SberPM** -- ML-integrated process mining
- **ProM** (Java) -- plugin-based architecture, academic standard
- **bupaR** (R) -- ecosystem separation pattern

Our goal is to get inspiration without copying from them and combine the good elements that work with new elements that we bring in (in the form of AI)

---

## 2. Technical Decisions

| Decision | Choice | Rationale |
|---|---|---|
| Project layout | `src/` layout | Prevents accidental imports of uninstalled code; modern best practice |
| Data representation | DataFrame-first `EventLog` | pandas operations are 10-100x faster than iterating Event objects; algorithms work on DataFrame directly |
| Model classes | Frozen dataclasses with `slots=True` | Memory efficiency, immutability prevents bugs, hashability for set membership |
| Algorithm config | Typed config dataclasses per algorithm | Replaces pm4py's `Dict[str, Any]`; IDE autocomplete, validation, documentation |
| Interfaces | Protocol-based (structural subtyping) | Third parties can implement without inheriting |
| API pattern | Two-layer (high-level convenience + low-level algorithms) | Clean user API while preserving algorithm extensibility |
| Import strategy | Lazy imports in high-level modules | Only import algorithm code when called; keeps `import synamine` fast |
| Model conversion | BFS conversion registry | Automatic conversion chaining; add one converter, get transitive paths free |
| Dependencies | Optional groups for viz/ml/llm | Minimal install for core process mining; users opt into heavy deps |
| Dev dependencies | `dependency-groups` | Not published to PyPI; clean separation |
| Dispatching | `match` statements | Python 3.12+ enables clean, exhaustive pattern matching |
| Documentation | MkDocs Material + GitHub Pages | Markdown-based, auto-deploys on push to main, API docs auto-generated from docstrings via mkdocstrings. Free hosting via GitHub Pages. |

### Key Improvements Over pm4py

1. `src/` layout instead of flat layout
2. Full type annotations with protocols/generics
3. Typed config dataclasses instead of `Dict[str, Any]` parameters
4. DataFrame-first (no legacy EventLog/EventStream dichotomy)
5. `pyproject.toml` with uv instead of `setup.py`
6. Clean module-level API (~50 exports, not hundreds)
7. BFS-based conversion registry instead of manual dispatch

---

## 3. Directory Structure

```
synamine-core/
├── .github/
│   ├── workflows/
│   │   ├── ci.yml                    # Main CI: lint, type-check, test
│   │   ├── release.yml               # PyPI publish on tag
│   │   └── docs.yml                  # Build and deploy docs
│   ├── ISSUE_TEMPLATE/
│   │   ├── bug_report.yml
│   │   └── feature_request.yml
│   └── dependabot.yml
│
├── docs/
│   ├── index.md                      # Homepage
│   ├── getting-started/
│   │   ├── installation.md
│   │   ├── quickstart.md
│   │   └── concepts.md
│   ├── guides/
│   │   ├── event-logs.md
│   │   ├── discovery.md
│   │   ├── conformance.md
│   │   ├── ai-ml.md
│   │   └── ai-llm.md
│   ├── api/                          # Auto-generated from docstrings via mkdocstrings
│   │   ├── models.md
│   │   ├── io.md
│   │   ├── discovery.md
│   │   ├── conformance.md
│   │   ├── filtering.md
│   │   ├── statistics.md
│   │   ├── visualization.md
│   │   ├── ml.md
│   │   └── llm.md
│   └── changelog.md
│
├── mkdocs.yml                        # MkDocs Material config
│
├── examples/
│   ├── 01_loading_event_logs.py
│   ├── 02_dfg_and_variant_trie.py    # First example: DFG + dendrogram
│   ├── 03_process_discovery.py
│   ├── 04_conformance_checking.py
│   ├── 05_performance_analysis.py
│   ├── 06_ml_clustering.py
│   └── 07_llm_querying.py
│
├── src/
│   └── synamine/
│       ├── __init__.py               # Clean public API (< 50 re-exports)
│       ├── py.typed                   # PEP 561 marker
│       ├── _version.py               # Dynamic version
│       │
│       ├── # ── HIGH-LEVEL API MODULES ──
│       ├── read.py                   # synamine.read_xes(), read_csv(), ...
│       ├── write.py                  # synamine.write_xes(), write_csv(), ...
│       ├── discover.py               # synamine.discover_petri_net(), ...
│       ├── conformance.py            # synamine.check_conformance(), ...
│       ├── convert.py                # synamine.convert_to_petri_net(), ...
│       ├── filter.py                 # synamine.filter_by_activity(), ...
│       ├── stats.py                  # synamine.get_variants(), ...
│       ├── viz.py                    # synamine.view_petri_net(), ...
│       ├── ml.py                     # synamine.cluster_traces(), ...
│       ├── llm.py                    # synamine.ask(), synamine.describe(), ...
│       │
│       ├── # ── CORE TYPES & PROTOCOLS ──
│       ├── _types/
│       │   ├── __init__.py
│       │   ├── _protocols.py         # All Protocol definitions
│       │   ├── _enums.py             # Shared enums
│       │   └── _aliases.py           # Type aliases
│       │
│       ├── # ── DATA MODELS ──
│       ├── models/
│       │   ├── __init__.py           # Re-exports all model classes
│       │   ├── log.py                # EventLog, Trace, Event
│       │   ├── ocel.py               # OcelLog, OcelEvent, OcelObject
│       │   ├── petri_net.py          # PetriNet, Place, Transition, Arc, Marking
│       │   ├── process_tree.py       # ProcessTree, Operator
│       │   ├── bpmn.py               # BpmnGraph, BpmnNode, BpmnEdge
│       │   ├── dfg.py                # DirectlyFollowsGraph
│       │   ├── variant_trie.py       # VariantTrie, VariantTrieNode (prefix tree of trace variants)
│       │   ├── heuristic_net.py      # HeuristicNet
│       │   └── transition_system.py  # TransitionSystem
│       │
│       ├── # ── IO (IMPORT/EXPORT) ──
│       ├── io/
│       │   ├── __init__.py
│       │   ├── xes/
│       │   │   ├── __init__.py
│       │   │   ├── importer.py       # XES -> EventLog
│       │   │   └── exporter.py       # EventLog -> XES
│       │   ├── csv/
│       │   │   ├── __init__.py
│       │   │   ├── importer.py
│       │   │   └── exporter.py
│       │   ├── parquet/
│       │   │   ├── __init__.py
│       │   │   ├── importer.py
│       │   │   └── exporter.py
│       │   ├── ocel/
│       │   │   ├── __init__.py
│       │   │   ├── json_importer.py
│       │   │   ├── json_exporter.py
│       │   │   ├── xml_importer.py
│       │   │   ├── xml_exporter.py
│       │   │   ├── sqlite_importer.py
│       │   │   └── sqlite_exporter.py
│       │   ├── bpmn/
│       │   │   ├── __init__.py
│       │   │   ├── importer.py       # BPMN XML -> BpmnGraph
│       │   │   └── exporter.py
│       │   └── pnml/
│       │       ├── __init__.py
│       │       ├── importer.py       # PNML -> PetriNet
│       │       └── exporter.py
│       │
│       ├── # ── ALGORITHMS ──
│       ├── algo/
│       │   ├── __init__.py
│       │   │
│       │   ├── discovery/
│       │   │   ├── __init__.py
│       │   │   ├── _base.py          # DiscoveryAlgorithm protocol
│       │   │   ├── alpha/
│       │   │   │   ├── __init__.py   # apply() factory function
│       │   │   │   ├── _config.py    # AlphaConfig dataclass
│       │   │   │   └── _algorithm.py # Core implementation
│       │   │   ├── heuristic/
│       │   │   │   ├── __init__.py
│       │   │   │   ├── _config.py
│       │   │   │   └── _algorithm.py
│       │   │   ├── inductive/
│       │   │   │   ├── __init__.py
│       │   │   │   ├── _config.py
│       │   │   │   ├── _algorithm.py
│       │   │   │   └── _cuts.py      # Cut detection logic
│       │   │   └── dfg/
│       │   │       ├── __init__.py
│       │   │       ├── _config.py
│       │   │       └── _algorithm.py
│       │   │
│       │   ├── conformance/
│       │   │   ├── __init__.py
│       │   │   ├── _base.py          # ConformanceChecker protocol
│       │   │   ├── token_replay/
│       │   │   │   ├── __init__.py
│       │   │   │   ├── _config.py
│       │   │   │   └── _algorithm.py
│       │   │   └── alignments/
│       │   │       ├── __init__.py
│       │   │       ├── _config.py
│       │   │       └── _algorithm.py
│       │   │
│       │   ├── evaluation/
│       │   │   ├── __init__.py
│       │   │   ├── _base.py
│       │   │   ├── fitness/
│       │   │   │   ├── __init__.py
│       │   │   │   └── _algorithm.py
│       │   │   ├── precision/
│       │   │   │   ├── __init__.py
│       │   │   │   └── _algorithm.py
│       │   │   └── generalization/
│       │   │       ├── __init__.py
│       │   │       └── _algorithm.py
│       │   │
│       │   ├── conversion/
│       │   │   ├── __init__.py
│       │   │   ├── _registry.py      # Conversion graph / BFS dispatch
│       │   │   ├── petri_to_bpmn.py
│       │   │   ├── petri_to_tree.py
│       │   │   ├── tree_to_petri.py
│       │   │   ├── tree_to_bpmn.py
│       │   │   ├── bpmn_to_petri.py
│       │   │   ├── dfg_to_petri.py
│       │   │   └── hnet_to_petri.py
│       │   │
│       │   ├── filtering/
│       │   │   ├── __init__.py
│       │   │   ├── _base.py
│       │   │   ├── activity.py
│       │   │   ├── temporal.py
│       │   │   ├── variant.py
│       │   │   ├── path.py
│       │   │   ├── attribute.py
│       │   │   └── performance.py
│       │   │
│       │   ├── statistics/
│       │   │   ├── __init__.py
│       │   │   ├── variants.py
│       │   │   ├── activities.py
│       │   │   ├── start_end.py
│       │   │   ├── case_duration.py
│       │   │   ├── sojourn_time.py
│       │   │   └── service_time.py
│       │   │
│       │   └── performance/
│       │       ├── __init__.py
│       │       ├── _base.py
│       │       ├── bottleneck.py
│       │       ├── cycle_time.py
│       │       └── waiting_time.py
│       │
│       ├── # ── AI / ML ──
│       ├── ai/
│       │   ├── __init__.py
│       │   ├── ml/
│       │   │   ├── __init__.py
│       │   │   ├── _base.py          # ProcessMiner protocol (sklearn-like)
│       │   │   ├── clustering/
│       │   │   │   ├── __init__.py
│       │   │   │   ├── _config.py
│       │   │   │   ├── trace_clustering.py
│       │   │   │   └── variant_clustering.py
│       │   │   ├── prediction/
│       │   │   │   ├── __init__.py
│       │   │   │   ├── _config.py
│       │   │   │   ├── next_activity.py
│       │   │   │   ├── remaining_time.py
│       │   │   │   └── outcome.py
│       │   │   ├── anomaly/
│       │   │   │   ├── __init__.py
│       │   │   │   ├── _config.py
│       │   │   │   └── detector.py
│       │   │   └── features/
│       │   │       ├── __init__.py
│       │   │       ├── encoding.py    # Trace -> feature vector
│       │   │       └── extraction.py  # Log-level feature extraction
│       │   └── llm/
│       │       ├── __init__.py
│       │       ├── _base.py           # LLMProvider protocol
│       │       ├── _context.py        # Process context builder for LLM
│       │       ├── providers/
│       │       │   ├── __init__.py
│       │       │   ├── openai.py
│       │       │   ├── anthropic.py
│       │       │   └── ollama.py      # Local LLM support
│       │       ├── querying.py        # Natural language -> filter/stats
│       │       ├── description.py     # Process model -> NL description
│       │       └── analysis.py        # LLM-assisted bottleneck/root cause
│       │
│       ├── # ── VISUALIZATION ──
│       ├── visualization/
│       │   ├── __init__.py
│       │   ├── _base.py              # Visualizer protocol
│       │   ├── _common.py            # Shared rendering utilities
│       │   ├── petri_net.py
│       │   ├── bpmn.py
│       │   ├── dfg.py
│       │   ├── process_tree.py
│       │   ├── variant_trie.py        # Dendrogram-style variant trie visualization
│       │   ├── dotted_chart.py
│       │   └── performance_map.py
│       │
│       ├── # ── UTILITIES ──
│       └── utils/
│           ├── __init__.py
│           ├── dataframe.py          # DataFrame helpers (pandas/polars)
│           ├── constants.py          # Column names, defaults
│           ├── validation.py         # Input validation decorators
│           └── compression.py        # Gzip/bz2 transparent handling
│
├── tests/
│   ├── conftest.py                   # Shared fixtures (sample logs, models)
│   ├── data/                         # Test data files
│   │   ├── running_example.xes
│   │   ├── running_example.csv
│   │   ├── running_example.parquet
│   │   ├── sample_ocel.json
│   │   └── sample_bpmn.bpmn
│   ├── test_read.py
│   ├── test_write.py
│   ├── test_discover.py
│   ├── test_conformance.py
│   ├── test_convert.py
│   ├── test_filter.py
│   ├── test_stats.py
│   ├── models/
│   │   ├── test_log.py
│   │   ├── test_petri_net.py
│   │   ├── test_process_tree.py
│   │   ├── test_bpmn.py
│   │   ├── test_dfg.py
│   │   ├── test_variant_trie.py
│   │   └── test_ocel.py
│   ├── io/
│   │   ├── test_xes.py
│   │   ├── test_csv.py
│   │   ├── test_parquet.py
│   │   ├── test_ocel_io.py
│   │   └── test_pnml.py
│   ├── algo/
│   │   ├── discovery/
│   │   │   ├── test_alpha.py
│   │   │   ├── test_heuristic.py
│   │   │   ├── test_inductive.py
│   │   │   └── test_dfg_discovery.py
│   │   ├── conformance/
│   │   │   ├── test_token_replay.py
│   │   │   └── test_alignments.py
│   │   ├── evaluation/
│   │   │   ├── test_fitness.py
│   │   │   ├── test_precision.py
│   │   │   └── test_generalization.py
│   │   ├── conversion/
│   │   │   └── test_conversions.py
│   │   ├── filtering/
│   │   │   ├── test_activity_filter.py
│   │   │   ├── test_temporal_filter.py
│   │   │   └── test_variant_filter.py
│   │   ├── statistics/
│   │   │   └── test_statistics.py
│   │   └── performance/
│   │       └── test_performance.py
│   ├── ai/
│   │   ├── ml/
│   │   │   ├── test_clustering.py
│   │   │   ├── test_prediction.py
│   │   │   ├── test_anomaly.py
│   │   │   └── test_features.py
│   │   └── llm/
│   │       ├── test_querying.py
│   │       ├── test_description.py
│   │       └── test_providers.py
│   └── visualization/
│       └── test_viz.py
│
├── benchmarks/
│   ├── bench_io.py
│   ├── bench_discovery.py
│   └── bench_conformance.py
│
├── pyproject.toml
├── uv.lock                           # Generated by uv
├── LICENSE
├── README.md
├── SOP.md                            # This file
├── CONTRIBUTING.md
├── CHANGELOG.md
└── .pre-commit-config.yaml
```

---

## 4. Core Data Models

### 4.1 Shared Protocols (`src/synamine/_types/_protocols.py`)

```python
"""Core protocols defining structural interfaces for synamine."""
from __future__ import annotations

from typing import Protocol, runtime_checkable, Any
import pandas as pd


@runtime_checkable
class EventLogLike(Protocol):
    """Any object that can be used where an event log is expected."""
    def to_dataframe(self) -> pd.DataFrame: ...
    @property
    def case_id_column(self) -> str: ...
    @property
    def activity_column(self) -> str: ...
    @property
    def timestamp_column(self) -> str: ...


@runtime_checkable
class ProcessModel(Protocol):
    """Any object representing a discovered process model."""
    @property
    def model_type(self) -> str: ...
    def to_dict(self) -> dict[str, Any]: ...


@runtime_checkable
class DiscoveryAlgorithm[LogT: EventLogLike, ModelT: ProcessModel](Protocol):
    """Protocol for all process discovery algorithms."""
    def apply(self, log: LogT) -> ModelT: ...


@runtime_checkable
class ConformanceChecker[ResultT](Protocol):
    """Protocol for all conformance checking algorithms."""
    def apply(self, log: EventLogLike, model: ProcessModel) -> ResultT: ...


@runtime_checkable
class Visualizer[ModelT](Protocol):
    """Protocol for model visualizers."""
    def render(self, model: ModelT) -> bytes: ...
    def view(self, model: ModelT) -> None: ...
    def save(self, model: ModelT, path: str) -> None: ...
```

### 4.2 Constants (`src/synamine/utils/constants.py`)

```python
"""Standard column names and defaults used throughout synamine."""
from typing import Final

# Standard XES column names
CASE_ID: Final[str] = "case:concept:name"
ACTIVITY: Final[str] = "concept:name"
TIMESTAMP: Final[str] = "time:timestamp"
RESOURCE: Final[str] = "org:resource"
LIFECYCLE: Final[str] = "lifecycle:transition"
COST: Final[str] = "cost:total"

# Default column names (for CSV/user data)
DEFAULT_CASE_ID: Final[str] = "case_id"
DEFAULT_ACTIVITY: Final[str] = "activity"
DEFAULT_TIMESTAMP: Final[str] = "timestamp"
```

### 4.3 EventLog (`src/synamine/models/log.py`)

The central data structure. DataFrame-first: algorithms work on the DataFrame directly.

```python
"""Event log data models -- DataFrame-first design."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Iterator

import pandas as pd

from synamine.utils.constants import DEFAULT_CASE_ID, DEFAULT_ACTIVITY, DEFAULT_TIMESTAMP


@dataclass(frozen=True, slots=True)
class EventLogSchema:
    """Defines the column mapping for an event log DataFrame."""
    case_id: str = DEFAULT_CASE_ID
    activity: str = DEFAULT_ACTIVITY
    timestamp: str = DEFAULT_TIMESTAMP
    resource: str | None = None
    cost: str | None = None
    lifecycle: str | None = None
    extra_attributes: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True, slots=True)
class Event:
    """A single event within a trace."""
    activity: str
    timestamp: datetime
    resource: str | None = None
    attributes: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True, slots=True)
class Trace:
    """An ordered sequence of events belonging to a single case."""
    case_id: str
    events: tuple[Event, ...]
    attributes: dict[str, Any] = field(default_factory=dict)

    def __len__(self) -> int:
        return len(self.events)

    def __iter__(self) -> Iterator[Event]:
        return iter(self.events)

    @property
    def activities(self) -> tuple[str, ...]:
        return tuple(e.activity for e in self.events)

    @property
    def duration(self) -> float | None:
        if len(self.events) >= 2:
            return (self.events[-1].timestamp - self.events[0].timestamp).total_seconds()
        return None


class EventLog:
    """
    Primary event log representation, backed by a pandas DataFrame.

    All algorithms accept EventLog. Internally wraps a DataFrame for
    performance; exposes trace-level iteration for convenience.
    """

    def __init__(
        self,
        data: pd.DataFrame,
        schema: EventLogSchema | None = None,
    ) -> None:
        self._data = data.copy()
        self._schema = schema or EventLogSchema()
        self._validate()

    def _validate(self) -> None:
        required = [self._schema.case_id, self._schema.activity, self._schema.timestamp]
        missing = [c for c in required if c not in self._data.columns]
        if missing:
            raise ValueError(f"Missing required columns: {missing}")
        if not pd.api.types.is_datetime64_any_dtype(self._data[self._schema.timestamp]):
            self._data[self._schema.timestamp] = pd.to_datetime(
                self._data[self._schema.timestamp]
            )

    @property
    def schema(self) -> EventLogSchema:
        return self._schema

    @property
    def case_id_column(self) -> str:
        return self._schema.case_id

    @property
    def activity_column(self) -> str:
        return self._schema.activity

    @property
    def timestamp_column(self) -> str:
        return self._schema.timestamp

    def to_dataframe(self) -> pd.DataFrame:
        return self._data.copy()

    @property
    def df(self) -> pd.DataFrame:
        return self._data

    def __len__(self) -> int:
        return self._data[self._schema.case_id].nunique()

    def __iter__(self) -> Iterator[Trace]:
        for case_id, group in self._data.groupby(self._schema.case_id, sort=False):
            events = tuple(
                Event(
                    activity=row[self._schema.activity],
                    timestamp=row[self._schema.timestamp],
                    resource=row.get(self._schema.resource) if self._schema.resource else None,
                    attributes={
                        k: v for k, v in row.items()
                        if k not in {self._schema.case_id, self._schema.activity,
                                     self._schema.timestamp}
                    },
                )
                for _, row in group.sort_values(self._schema.timestamp).iterrows()
            )
            yield Trace(case_id=str(case_id), events=events)

    @property
    def num_events(self) -> int:
        return len(self._data)

    @property
    def num_cases(self) -> int:
        return self._data[self._schema.case_id].nunique()

    @property
    def activities(self) -> list[str]:
        return self._data[self._schema.activity].unique().tolist()

    def __repr__(self) -> str:
        return (
            f"EventLog(cases={self.num_cases}, events={self.num_events}, "
            f"activities={len(self.activities)})"
        )
```

### 4.4 PetriNet (`src/synamine/models/petri_net.py`)

```python
"""Petri net data model with full type safety."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any
from enum import Enum, auto


@dataclass(frozen=True, slots=True, eq=True)
class Place:
    name: str
    properties: dict[str, Any] = field(default_factory=dict, compare=False)

    def __hash__(self) -> int:
        return hash(self.name)


@dataclass(frozen=True, slots=True, eq=True)
class Transition:
    name: str
    label: str | None = None  # None = invisible/tau transition
    properties: dict[str, Any] = field(default_factory=dict, compare=False)

    @property
    def is_silent(self) -> bool:
        return self.label is None

    def __hash__(self) -> int:
        return hash(self.name)


class ArcDirection(Enum):
    PLACE_TO_TRANSITION = auto()
    TRANSITION_TO_PLACE = auto()


@dataclass(frozen=True, slots=True)
class Arc:
    source: Place | Transition
    target: Place | Transition
    weight: int = 1

    @property
    def direction(self) -> ArcDirection:
        if isinstance(self.source, Place) and isinstance(self.target, Transition):
            return ArcDirection.PLACE_TO_TRANSITION
        return ArcDirection.TRANSITION_TO_PLACE


@dataclass(frozen=True, slots=True)
class Marking:
    tokens: dict[Place, int] = field(default_factory=dict)

    def __getitem__(self, place: Place) -> int:
        return self.tokens.get(place, 0)

    def __contains__(self, place: Place) -> bool:
        return place in self.tokens and self.tokens[place] > 0


@dataclass
class PetriNet:
    name: str = ""
    places: set[Place] = field(default_factory=set)
    transitions: set[Transition] = field(default_factory=set)
    arcs: set[Arc] = field(default_factory=set)
    initial_marking: Marking = field(default_factory=Marking)
    final_marking: Marking = field(default_factory=Marking)

    @property
    def model_type(self) -> str:
        return "petri_net"

    def add_place(self, name: str, **properties: Any) -> Place:
        p = Place(name=name, properties=properties)
        self.places.add(p)
        return p

    def add_transition(self, name: str, label: str | None = None, **properties: Any) -> Transition:
        t = Transition(name=name, label=label, properties=properties)
        self.transitions.add(t)
        return t

    def add_arc(self, source: Place | Transition, target: Place | Transition, weight: int = 1) -> Arc:
        arc = Arc(source=source, target=target, weight=weight)
        self.arcs.add(arc)
        return arc

    def preset(self, node: Place | Transition) -> set[Place | Transition]:
        return {a.source for a in self.arcs if a.target == node}

    def postset(self, node: Place | Transition) -> set[Place | Transition]:
        return {a.target for a in self.arcs if a.source == node}

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "places": [p.name for p in self.places],
            "transitions": [{"name": t.name, "label": t.label} for t in self.transitions],
            "arcs": [
                {"source": a.source.name, "target": a.target.name, "weight": a.weight}
                for a in self.arcs
            ],
        }
```

### 4.5 ProcessTree (`src/synamine/models/process_tree.py`)

```python
"""Process tree data model."""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Iterator


class Operator(Enum):
    SEQUENCE = "->"
    XOR = "X"
    PARALLEL = "+"
    LOOP = "*"
    OR = "O"

    def __str__(self) -> str:
        return self.value


@dataclass
class ProcessTree:
    operator: Operator | None = None
    label: str | None = None      # Activity name for leaf; None = tau
    parent: ProcessTree | None = field(default=None, repr=False, compare=False)
    children: list[ProcessTree] = field(default_factory=list)

    @property
    def is_leaf(self) -> bool:
        return self.operator is None

    @property
    def is_tau(self) -> bool:
        return self.is_leaf and self.label is None

    @property
    def model_type(self) -> str:
        return "process_tree"

    def add_child(self, child: ProcessTree) -> None:
        child.parent = self
        self.children.append(child)

    def leaves(self) -> Iterator[ProcessTree]:
        if self.is_leaf:
            yield self
        else:
            for child in self.children:
                yield from child.leaves()

    def __repr__(self) -> str:
        if self.is_leaf:
            return self.label if self.label else "tau"
        child_repr = ", ".join(repr(c) for c in self.children)
        return f"{self.operator}({child_repr})"

    def to_dict(self) -> dict[str, Any]:
        if self.is_leaf:
            return {"label": self.label}
        return {
            "operator": str(self.operator),
            "children": [c.to_dict() for c in self.children],
        }
```

### 4.6 BPMN (`src/synamine/models/bpmn.py`)

```python
"""BPMN 2.0 graph data model."""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Any


class BpmnNodeType(Enum):
    TASK = auto()
    START_EVENT = auto()
    END_EVENT = auto()
    EXCLUSIVE_GATEWAY = auto()     # XOR
    PARALLEL_GATEWAY = auto()      # AND
    INCLUSIVE_GATEWAY = auto()      # OR
    INTERMEDIATE_EVENT = auto()
    SUB_PROCESS = auto()


@dataclass(frozen=True, slots=True)
class BpmnNode:
    id: str
    name: str
    node_type: BpmnNodeType
    properties: dict[str, Any] = field(default_factory=dict, compare=False)

    def __hash__(self) -> int:
        return hash(self.id)


@dataclass(frozen=True, slots=True)
class BpmnEdge:
    id: str
    source: BpmnNode
    target: BpmnNode
    name: str = ""
    condition: str | None = None

    def __hash__(self) -> int:
        return hash(self.id)


@dataclass
class BpmnGraph:
    name: str = ""
    nodes: set[BpmnNode] = field(default_factory=set)
    edges: set[BpmnEdge] = field(default_factory=set)

    @property
    def model_type(self) -> str:
        return "bpmn"

    def add_node(self, id: str, name: str, node_type: BpmnNodeType, **props: Any) -> BpmnNode:
        node = BpmnNode(id=id, name=name, node_type=node_type, properties=props)
        self.nodes.add(node)
        return node

    def add_edge(self, id: str, source: BpmnNode, target: BpmnNode, **kwargs: Any) -> BpmnEdge:
        edge = BpmnEdge(id=id, source=source, target=target, **kwargs)
        self.edges.add(edge)
        return edge

    def get_start_events(self) -> list[BpmnNode]:
        return [n for n in self.nodes if n.node_type == BpmnNodeType.START_EVENT]

    def get_end_events(self) -> list[BpmnNode]:
        return [n for n in self.nodes if n.node_type == BpmnNodeType.END_EVENT]

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "nodes": [{"id": n.id, "name": n.name, "type": n.node_type.name} for n in self.nodes],
            "edges": [{"id": e.id, "source": e.source.id, "target": e.target.id} for e in self.edges],
        }
```

### 4.7 DirectlyFollowsGraph (`src/synamine/models/dfg.py`)

```python
"""Directly-Follows Graph data model."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class DirectlyFollowsGraph:
    edges: dict[tuple[str, str], int] = field(default_factory=dict)
    start_activities: dict[str, int] = field(default_factory=dict)
    end_activities: dict[str, int] = field(default_factory=dict)

    @property
    def model_type(self) -> str:
        return "dfg"

    @property
    def activities(self) -> set[str]:
        acts: set[str] = set()
        for src, tgt in self.edges:
            acts.add(src)
            acts.add(tgt)
        return acts | set(self.start_activities) | set(self.end_activities)

    def add_edge(self, source: str, target: str, count: int = 1) -> None:
        key = (source, target)
        self.edges[key] = self.edges.get(key, 0) + count

    def get_successors(self, activity: str) -> dict[str, int]:
        return {tgt: c for (src, tgt), c in self.edges.items() if src == activity}

    def get_predecessors(self, activity: str) -> dict[str, int]:
        return {src: c for (src, tgt), c in self.edges.items() if tgt == activity}

    def filter_by_frequency(self, min_count: int) -> DirectlyFollowsGraph:
        return DirectlyFollowsGraph(
            edges={k: v for k, v in self.edges.items() if v >= min_count},
            start_activities=self.start_activities.copy(),
            end_activities=self.end_activities.copy(),
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "edges": {f"{s}->{t}": c for (s, t), c in self.edges.items()},
            "start_activities": self.start_activities,
            "end_activities": self.end_activities,
        }
```

### 4.8 VariantTrie (`src/synamine/models/variant_trie.py`)

A prefix tree (trie) built from trace variants. Each path from root to leaf represents
a unique variant. Branch points show where process executions diverge. Visualized as
a dendrogram.

```python
"""Variant Trie -- prefix tree of trace variants for dendrogram visualization."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Iterator

from synamine.models.log import EventLog


@dataclass
class VariantTrieNode:
    """A node in the variant trie."""
    activity: str | None = None         # None for root node
    count: int = 0                      # Number of traces passing through this node
    end_count: int = 0                  # Number of traces ending at this node
    depth: int = 0
    children: dict[str, VariantTrieNode] = field(default_factory=dict)
    parent: VariantTrieNode | None = field(default=None, repr=False, compare=False)

    @property
    def is_root(self) -> bool:
        return self.activity is None

    @property
    def is_leaf(self) -> bool:
        return len(self.children) == 0

    @property
    def is_branching(self) -> bool:
        """True if this node has more than one child (a divergence point)."""
        return len(self.children) > 1

    @property
    def frequency(self) -> float:
        """Proportion of total traces passing through this node."""
        root = self
        while root.parent is not None:
            root = root.parent
        return self.count / root.count if root.count > 0 else 0.0

    def __repr__(self) -> str:
        label = self.activity or "ROOT"
        return f"TrieNode({label}, count={self.count}, children={len(self.children)})"


@dataclass
class VariantTrie:
    """
    A prefix tree of trace variants.

    Built from an EventLog, each path root->leaf represents a unique process variant.
    Branch points reveal where executions diverge. Designed for dendrogram visualization.

    Example
    -------
    >>> import synamine
    >>> log = synamine.read_csv("orders.csv")
    >>> trie = synamine.discover_variant_trie(log)
    >>> print(trie)
    VariantTrie(variants=5, traces=1000, max_depth=8)
    >>> synamine.view_variant_trie(trie)  # Opens dendrogram
    """
    root: VariantTrieNode = field(default_factory=VariantTrieNode)

    @property
    def model_type(self) -> str:
        return "variant_trie"

    @property
    def num_variants(self) -> int:
        """Count of unique variants (leaf nodes)."""
        return sum(1 for _ in self.leaves())

    @property
    def num_traces(self) -> int:
        """Total traces represented in the trie."""
        return self.root.count

    @property
    def max_depth(self) -> int:
        """Length of the longest variant."""
        return max((n.depth for n in self.leaves()), default=0)

    # ── Construction ──

    @classmethod
    def from_log(cls, log: EventLog) -> VariantTrie:
        """
        Build a variant trie from an event log.

        Parameters
        ----------
        log : EventLog
            The event log to build the trie from.

        Returns
        -------
        VariantTrie
            The constructed prefix tree.
        """
        trie = cls()
        df = log.df
        schema = log.schema

        for _, group in df.groupby(schema.case_id, sort=False):
            activities = group.sort_values(schema.timestamp)[schema.activity].tolist()
            trie._insert(activities)

        return trie

    def _insert(self, activities: list[str]) -> None:
        """Insert a single trace (activity sequence) into the trie."""
        self.root.count += 1
        node = self.root
        for i, activity in enumerate(activities):
            if activity not in node.children:
                child = VariantTrieNode(
                    activity=activity,
                    depth=i + 1,
                    parent=node,
                )
                node.children[activity] = child
            node = node.children[activity]
            node.count += 1
        node.end_count += 1

    # ── Traversal ──

    def leaves(self) -> Iterator[VariantTrieNode]:
        """Yield all leaf nodes (variant endpoints)."""
        def _walk(node: VariantTrieNode) -> Iterator[VariantTrieNode]:
            if node.is_leaf:
                yield node
            for child in node.children.values():
                yield from _walk(child)
        yield from _walk(self.root)

    def branches(self) -> Iterator[VariantTrieNode]:
        """Yield all branching nodes (divergence points)."""
        def _walk(node: VariantTrieNode) -> Iterator[VariantTrieNode]:
            if node.is_branching:
                yield node
            for child in node.children.values():
                yield from _walk(child)
        yield from _walk(self.root)

    def variants(self) -> Iterator[tuple[tuple[str, ...], int]]:
        """
        Yield all variants as (activity_sequence, count) tuples,
        sorted by count descending.
        """
        result: list[tuple[tuple[str, ...], int]] = []

        def _walk(node: VariantTrieNode, path: list[str]) -> None:
            if node.activity is not None:
                path.append(node.activity)
            if node.end_count > 0:
                result.append((tuple(path), node.end_count))
            for child in node.children.values():
                _walk(child, path.copy())

        _walk(self.root, [])
        result.sort(key=lambda x: x[1], reverse=True)
        yield from result

    def prune(self, min_count: int) -> VariantTrie:
        """Return a new trie with branches below min_count removed."""
        new_trie = VariantTrie()
        for variant, count in self.variants():
            if count >= min_count:
                for _ in range(count):
                    new_trie._insert(list(variant))
        return new_trie

    # ── Serialization ──

    def to_dict(self) -> dict[str, Any]:
        def _node_to_dict(node: VariantTrieNode) -> dict[str, Any]:
            d: dict[str, Any] = {
                "activity": node.activity,
                "count": node.count,
                "end_count": node.end_count,
            }
            if node.children:
                d["children"] = {
                    k: _node_to_dict(v) for k, v in node.children.items()
                }
            return d
        return _node_to_dict(self.root)

    def __repr__(self) -> str:
        return (
            f"VariantTrie(variants={self.num_variants}, "
            f"traces={self.num_traces}, max_depth={self.max_depth})"
        )
```

### 4.9 OCEL 2.0 (`src/synamine/models/ocel.py`)

```python
"""Object-Centric Event Log (OCEL 2.0) data model."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

import pandas as pd


@dataclass(frozen=True, slots=True)
class OcelEventType:
    name: str
    attributes: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True, slots=True)
class OcelObjectType:
    name: str
    attributes: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True, slots=True)
class OcelEvent:
    id: str
    event_type: str
    timestamp: datetime
    attributes: dict[str, Any] = field(default_factory=dict)
    related_objects: dict[str, str] = field(default_factory=dict)  # obj_id -> qualifier


@dataclass(frozen=True, slots=True)
class OcelObject:
    id: str
    object_type: str
    attributes: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True, slots=True)
class OcelObjectRelation:
    source_id: str
    target_id: str
    qualifier: str


@dataclass
class OcelLog:
    event_types: dict[str, OcelEventType] = field(default_factory=dict)
    object_types: dict[str, OcelObjectType] = field(default_factory=dict)
    events: dict[str, OcelEvent] = field(default_factory=dict)
    objects: dict[str, OcelObject] = field(default_factory=dict)
    object_relations: list[OcelObjectRelation] = field(default_factory=list)
    global_attributes: dict[str, Any] = field(default_factory=dict)

    def events_to_dataframe(self) -> pd.DataFrame: ...
    def objects_to_dataframe(self) -> pd.DataFrame: ...
    def relations_to_dataframe(self) -> pd.DataFrame: ...
    def flatten(self, object_type: str) -> EventLog: ...
```

---

## 5. Algorithm Architecture

### 5.1 The Variant Pattern

Every algorithm follows this structure:

```
algo/<category>/<algorithm>/
    __init__.py      # Re-exports apply() and Config
    _config.py       # Typed dataclass configuration
    _algorithm.py    # Core implementation with apply() function
```

Each `_config.py` extends a base config:

```python
from dataclasses import dataclass
from synamine.algo.discovery._base import DiscoveryConfig

@dataclass(frozen=True, slots=True)
class AlphaConfig(DiscoveryConfig):
    variant: str = "classic"  # "classic", "plus"
```

Each `_algorithm.py` has a standardized `apply()`:

```python
def apply(log: EventLog, config: AlphaConfig | None = None) -> PetriNet:
    cfg = config or AlphaConfig()
    # Implementation here...
```

### 5.2 Conversion Registry (`src/synamine/algo/conversion/_registry.py`)

BFS-based dispatch system for model conversions:

```python
"""Conversion registry: automatically finds shortest path between model types."""
from __future__ import annotations

from collections import defaultdict, deque
from typing import Callable, Any

from synamine._types._protocols import ProcessModel

ConversionFn = Callable[[ProcessModel], ProcessModel]
_CONVERSIONS: dict[str, list[tuple[str, ConversionFn]]] = defaultdict(list)


def register_conversion(source_type: str, target_type: str, fn: ConversionFn) -> None:
    _CONVERSIONS[source_type].append((target_type, fn))


def convert(model: ProcessModel, target_type: str) -> ProcessModel:
    source_type = model.model_type
    if source_type == target_type:
        return model

    visited: set[str] = {source_type}
    queue: deque[tuple[str, list[tuple[str, ConversionFn]]]] = deque()
    queue.append((source_type, []))

    while queue:
        current, path = queue.popleft()
        for next_type, fn in _CONVERSIONS[current]:
            new_path = path + [(next_type, fn)]
            if next_type == target_type:
                result = model
                for _, convert_fn in new_path:
                    result = convert_fn(result)
                return result
            if next_type not in visited:
                visited.add(next_type)
                queue.append((next_type, new_path))

    raise ValueError(
        f"No conversion path from '{source_type}' to '{target_type}'. "
        f"Available source types: {list(_CONVERSIONS.keys())}"
    )
```

Each conversion module self-registers at import:

```python
# In tree_to_petri.py
from synamine.algo.conversion._registry import register_conversion

def tree_to_petri_net(model: ProcessTree) -> PetriNet: ...

register_conversion("process_tree", "petri_net", tree_to_petri_net)
```

### 5.3 AI/ML Base (`src/synamine/ai/ml/_base.py`)

Sklearn-inspired protocols for process mining ML:

```python
@runtime_checkable
class TraceEncoder(Protocol):
    def fit(self, log: EventLog) -> TraceEncoder: ...
    def transform(self, log: EventLog) -> np.ndarray: ...
    def fit_transform(self, log: EventLog) -> np.ndarray: ...

@runtime_checkable
class ProcessPredictor(Protocol):
    def fit(self, log: EventLog) -> ProcessPredictor: ...
    def predict(self, log: EventLog) -> np.ndarray: ...
    def predict_proba(self, log: EventLog) -> np.ndarray: ...

@runtime_checkable
class AnomalyDetector(Protocol):
    def fit(self, log: EventLog) -> AnomalyDetector: ...
    def detect(self, log: EventLog) -> pd.DataFrame: ...
```

### 5.4 LLM Provider (`src/synamine/ai/llm/_base.py`)

```python
@dataclass(frozen=True, slots=True)
class LLMConfig:
    model: str = ""
    temperature: float = 0.0
    max_tokens: int = 4096
    api_key: str | None = None
    base_url: str | None = None

@runtime_checkable
class LLMProvider(Protocol):
    def complete(self, prompt: str, system: str | None = None) -> str: ...
    def complete_structured(self, prompt: str, schema: dict, system: str | None = None) -> dict: ...
```

---

## 6. Public API Design

### Top-level `__init__.py` (~50 exports)

```python
"""
synamine: AI-powered process mining for Python.

    import synamine
    log = synamine.read_xes("log.xes")
    net = synamine.discover_petri_net(log, algorithm="inductive")
    synamine.view_petri_net(net)
"""
from synamine._version import __version__

# IO
from synamine.read import read_xes, read_csv, read_parquet, read_ocel_json, read_ocel_xml, read_ocel_sqlite, read_bpmn, read_pnml
from synamine.write import write_xes, write_csv, write_parquet, write_ocel_json, write_ocel_xml, write_bpmn, write_pnml

# Models
from synamine.models.log import EventLog, EventLogSchema, Trace, Event
from synamine.models.petri_net import PetriNet, Marking
from synamine.models.process_tree import ProcessTree, Operator
from synamine.models.bpmn import BpmnGraph
from synamine.models.dfg import DirectlyFollowsGraph
from synamine.models.variant_trie import VariantTrie
from synamine.models.ocel import OcelLog

# Discovery
from synamine.discover import discover_petri_net, discover_process_tree, discover_bpmn, discover_dfg, discover_heuristic_net, discover_variant_trie

# Conformance
from synamine.conformance import check_token_replay, check_alignments, evaluate_fitness, evaluate_precision, evaluate_generalization

# Conversion
from synamine.convert import convert_to_petri_net, convert_to_process_tree, convert_to_bpmn, convert_to_dfg

# Filtering
from synamine.filter import filter_by_activity, filter_by_variant, filter_by_timeframe, filter_by_path, filter_by_attribute, filter_by_performance

# Statistics
from synamine.stats import get_variants, get_activities, get_start_activities, get_end_activities, get_case_durations, get_service_time, get_sojourn_time

# Visualization
from synamine.viz import view_petri_net, view_bpmn, view_dfg, view_process_tree, view_variant_trie, view_dotted_chart, save_visualization

# AI/ML
from synamine.ml import cluster_traces, predict_next_activity, predict_remaining_time, predict_outcome, detect_anomalies

# AI/LLM
from synamine.llm import ask, describe, analyze, configure_llm
```

### High-Level Module Example: `discover.py`

```python
"""High-level discovery API -- delegates to algo modules."""
from __future__ import annotations

from typing import Literal

from synamine.models.log import EventLog
from synamine.models.petri_net import PetriNet
from synamine.models.process_tree import ProcessTree
from synamine.models.bpmn import BpmnGraph
from synamine.models.dfg import DirectlyFollowsGraph


def discover_petri_net(
    log: EventLog,
    *,
    algorithm: Literal["alpha", "heuristic", "inductive"] = "inductive",
    noise_threshold: float = 0.0,
    **kwargs,
) -> PetriNet:
    """
    Discover a Petri net from an event log.

    Parameters
    ----------
    log : EventLog
        The event log to analyze.
    algorithm : {"alpha", "heuristic", "inductive"}, default "inductive"
        The discovery algorithm to use.
    noise_threshold : float, default 0.0
        Noise filtering threshold (only for inductive/heuristic).

    Returns
    -------
    PetriNet
        The discovered Petri net with initial and final markings.

    Examples
    --------
    >>> import synamine
    >>> log = synamine.read_xes("order_process.xes")
    >>> net = synamine.discover_petri_net(log, algorithm="inductive", noise_threshold=0.2)
    >>> synamine.view_petri_net(net)
    """
    match algorithm:
        case "alpha":
            from synamine.algo.discovery.alpha import apply, AlphaConfig
            config = AlphaConfig(**kwargs)
            return apply(log, config)
        case "heuristic":
            from synamine.algo.discovery.heuristic import apply, HeuristicConfig
            config = HeuristicConfig(noise_threshold=noise_threshold, **kwargs)
            return apply(log, config)
        case "inductive":
            from synamine.algo.discovery.inductive import apply, InductiveConfig
            config = InductiveConfig(noise_threshold=noise_threshold, **kwargs)
            return apply(log, config)
        case _:
            raise ValueError(
                f"Unknown algorithm '{algorithm}'. "
                f"Choose from: 'alpha', 'heuristic', 'inductive'"
            )


def discover_variant_trie(
    log: EventLog,
    *,
    min_count: int = 1,
) -> VariantTrie:
    """
    Build a variant trie (prefix tree) from an event log.

    The trie represents all trace variants as a tree structure where
    shared prefixes are merged. Designed for dendrogram visualization.

    Parameters
    ----------
    log : EventLog
        The event log to analyze.
    min_count : int, default 1
        Prune variants with fewer than this many traces.

    Returns
    -------
    VariantTrie
        The variant prefix tree.

    Examples
    --------
    >>> import synamine
    >>> log = synamine.read_csv("orders.csv")
    >>> trie = synamine.discover_variant_trie(log)
    >>> synamine.view_variant_trie(trie)  # Opens dendrogram
    """
    from synamine.models.variant_trie import VariantTrie
    trie = VariantTrie.from_log(log)
    if min_count > 1:
        trie = trie.prune(min_count)
    return trie
```

### First Example: DFG + Variant Trie Dendrogram (`examples/02_dfg_and_variant_trie.py`)

```python
"""
Example: Discover a DFG and a Variant Trie from an event log.

The variant trie shows how process executions share common prefixes
and then diverge -- visualized as a dendrogram.
"""
import synamine

# Load an event log
log = synamine.read_csv("data/orders.csv", case_id="order_id", activity="step", timestamp="ts")
print(log)
# EventLog(cases=1200, events=8400, activities=12)

# 1. Discover and view a DFG
dfg = synamine.discover_dfg(log)
synamine.view_dfg(dfg)

# 2. Discover and view a Variant Trie as dendrogram
trie = synamine.discover_variant_trie(log, min_count=5)
print(trie)
# VariantTrie(variants=23, traces=1180, max_depth=9)

# List top variants
for variant, count in list(trie.variants())[:5]:
    print(f"  {' -> '.join(variant)}  ({count} traces)")

# View as dendrogram
synamine.view_variant_trie(trie)

# Save to file
synamine.save_visualization(trie, "variant_dendrogram.svg")
```

### Variant Trie Dendrogram Visualization (`src/synamine/visualization/variant_trie.py`)

The dendrogram renders top-down or left-to-right. Each node is labeled with the activity
name and annotated with trace count/percentage. Branch widths are proportional to trace
frequency. Color intensity encodes the proportion of traces flowing through each branch.

```
Rendering approach:
- Backend: matplotlib (for the dendrogram layout) + graphviz (optional, for tree layout)
- Each branch width proportional to node.count / root.count
- Color gradient: high-frequency branches darker, low-frequency lighter
- Labels: activity name + count (e.g., "Validate Payment (450)")
- Leaf labels include the full variant percentage
- Pruning threshold shown as a dashed line
- Interactive: optional hover for full variant path (in notebook/HTML export)
```

Visual example of the output:

```
                          [ROOT] (1000)
                         /       \
                   [Register]    [Register]
                   (800)          (200)
                   /    \            \
            [Validate] [Check]    [Express]
             (600)     (200)       (200)
             /   \        \          \
        [Pick]  [Flag]  [Pick]    [Ship]
        (500)   (100)   (200)      (200)
          |       |       |          |
        [Pack]  [Review] [Pack]   [Close]
        (500)   (100)    (200)     (200)
          |       |       |
        [Ship]  [Ship]  [Ship]
        (500)   (100)   (200)
          |       |       |
       [Close]  [Close] [Close]
```

---

## 7. Test Structure

### `tests/conftest.py` (shared fixtures)

```python
"""Shared test fixtures for synamine test suite."""
import pytest
import pandas as pd
from pathlib import Path

from synamine.models.log import EventLog, EventLogSchema

DATA_DIR = Path(__file__).parent / "data"


@pytest.fixture
def sample_df() -> pd.DataFrame:
    """A minimal event log DataFrame for testing."""
    return pd.DataFrame({
        "case_id": ["1", "1", "1", "2", "2", "2", "2"],
        "activity": ["A", "B", "C", "A", "B", "D", "C"],
        "timestamp": pd.to_datetime([
            "2024-01-01 10:00", "2024-01-01 11:00", "2024-01-01 12:00",
            "2024-01-02 10:00", "2024-01-02 11:00", "2024-01-02 12:00",
            "2024-01-02 13:00",
        ]),
    })


@pytest.fixture
def sample_log(sample_df: pd.DataFrame) -> EventLog:
    return EventLog(sample_df, EventLogSchema())


@pytest.fixture
def sample_xes_path() -> Path:
    return DATA_DIR / "running_example.xes"


@pytest.fixture
def sample_petri_net():
    from synamine.models.petri_net import PetriNet, Marking
    net = PetriNet(name="test")
    p_start = net.add_place("p_start")
    p_end = net.add_place("p_end")
    p_mid = net.add_place("p_mid")
    t_a = net.add_transition("t_a", label="A")
    t_b = net.add_transition("t_b", label="B")
    net.add_arc(p_start, t_a)
    net.add_arc(t_a, p_mid)
    net.add_arc(p_mid, t_b)
    net.add_arc(t_b, p_end)
    net.initial_marking = Marking(tokens={p_start: 1})
    net.final_marking = Marking(tokens={p_end: 1})
    return net
```

### Test naming convention

Tests mirror source paths:
- `src/synamine/models/log.py` -> `tests/models/test_log.py`
- `src/synamine/algo/discovery/alpha/_algorithm.py` -> `tests/algo/discovery/test_alpha.py`
- `src/synamine/read.py` -> `tests/test_read.py`

### Test markers

```python
@pytest.mark.slow        # Expensive tests (skip with -m "not slow")
@pytest.mark.integration # Tests needing external services
@pytest.mark.llm         # Tests needing LLM API access
```

---

## 8. pyproject.toml Configuration

```toml
[project]
name = "synamine"
version = "0.1.0"
description = "AI-powered process mining for Python. Fully open source, fully flexible, lightning fast."
readme = "README.md"
license = "MIT"
requires-python = ">=3.12"
authors = [
    { name = "Marcel Mueller" },
]
keywords = ["process-mining", "business-process", "analytics", "ai", "machine-learning"]
classifiers = [
    "Development Status :: 3 - Alpha",
    "Intended Audience :: Developers",
    "Intended Audience :: Science/Research",
    "License :: OSI Approved :: MIT License",
    "Operating System :: OS Independent",
    "Programming Language :: Python :: 3",
    "Programming Language :: Python :: 3.12",
    "Programming Language :: Python :: 3.13",
    "Topic :: Scientific/Engineering :: Artificial Intelligence",
    "Topic :: Office/Business",
    "Typing :: Typed",
]

dependencies = [
    "pandas>=2.2.0",
    "numpy>=1.26.0",
    "lxml>=5.0.0",
    "pyarrow>=15.0.0",
]

[project.optional-dependencies]
viz = [
    "graphviz>=0.20",
    "matplotlib>=3.8.0",
]
ml = [
    "scikit-learn>=1.4.0",
    "scipy>=1.12.0",
]
llm = [
    "openai>=1.12.0",
    "anthropic>=0.18.0",
    "httpx>=0.27.0",
]
polars = [
    "polars>=0.20.0",
]
all = [
    "synamine[viz,ml,llm,polars]",
]

[project.urls]
Homepage = "https://github.com/synamine/synamine-core"
Documentation = "https://synamine.readthedocs.io"
Repository = "https://github.com/synamine/synamine-core"
Issues = "https://github.com/synamine/synamine-core/issues"
Changelog = "https://github.com/synamine/synamine-core/blob/main/CHANGELOG.md"

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.hatch.build.targets.wheel]
packages = ["src/synamine"]

[dependency-groups]
dev = [
    "pytest>=8.0.0",
    "pytest-cov>=5.0.0",
    "pytest-xdist>=3.5.0",
    "hypothesis>=6.98.0",
    "ruff>=0.5.0",
    "mypy>=1.10.0",
    "pandas-stubs>=2.2.0",
    "pre-commit>=3.7.0",
    "mkdocs-material>=9.5.0",
    "mkdocstrings[python]>=0.24.0",
    "mkdocs-gen-files>=0.5.0",
    "mkdocs-literate-nav>=0.6.0",
]

[tool.ruff]
target-version = "py312"
line-length = 100
src = ["src"]

[tool.ruff.lint]
select = [
    "E", "W", "F", "I", "UP", "B", "SIM", "TCH", "RUF", "D", "ANN",
]
ignore = [
    "D100", "D104", "ANN101", "ANN102",
]

[tool.ruff.lint.pydocstyle]
convention = "numpy"

[tool.ruff.lint.isort]
known-first-party = ["synamine"]

[tool.mypy]
python_version = "3.12"
strict = true
warn_return_any = true
warn_unused_configs = true
disallow_untyped_defs = true
disallow_incomplete_defs = true
check_untyped_defs = true
no_implicit_optional = true
warn_redundant_casts = true
warn_unused_ignores = true
show_error_codes = true
namespace_packages = true
explicit_package_bases = true
mypy_path = "src"

[[tool.mypy.overrides]]
module = ["graphviz.*", "lxml.*", "scipy.*"]
ignore_missing_imports = true

[tool.pytest.ini_options]
testpaths = ["tests"]
addopts = [
    "-ra",
    "--strict-markers",
    "--strict-config",
    "-x",
    "--tb=short",
]
markers = [
    "slow: marks tests as slow (deselect with '-m \"not slow\"')",
    "integration: marks integration tests requiring external services",
    "llm: marks tests requiring LLM API access",
]
filterwarnings = [
    "error",
    "ignore::DeprecationWarning",
]

[tool.coverage.run]
source = ["synamine"]
branch = true

[tool.coverage.report]
show_missing = true
skip_covered = true
fail_under = 80
exclude_lines = [
    "pragma: no cover",
    "def __repr__",
    "if TYPE_CHECKING:",
    "@overload",
    "raise NotImplementedError",
    "\\.\\.\\.",
]
```

---

## 9. CI/CD Setup

### `.github/workflows/ci.yml`

```yaml
name: CI

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: true

jobs:
  lint:
    name: Lint & Format
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: astral-sh/setup-uv@v4
        with:
          version: "latest"
      - run: uv sync --group dev
      - run: uv run ruff check src/ tests/
      - run: uv run ruff format --check src/ tests/

  type-check:
    name: Type Check
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: astral-sh/setup-uv@v4
        with:
          version: "latest"
      - run: uv sync --group dev
      - run: uv run mypy src/synamine/

  test:
    name: Test (Python ${{ matrix.python-version }}, ${{ matrix.os }})
    runs-on: ${{ matrix.os }}
    strategy:
      fail-fast: false
      matrix:
        python-version: ["3.12", "3.13"]
        os: [ubuntu-latest, macos-latest, windows-latest]
    steps:
      - uses: actions/checkout@v4
      - uses: astral-sh/setup-uv@v4
        with:
          version: "latest"
      - run: uv python install ${{ matrix.python-version }}
      - run: uv sync --group dev --all-extras
      - run: uv run pytest --cov=synamine --cov-report=xml -m "not llm"
      - name: Upload coverage
        if: matrix.python-version == '3.12' && matrix.os == 'ubuntu-latest'
        uses: codecov/codecov-action@v4
        with:
          file: coverage.xml
```

### `.github/workflows/release.yml`

```yaml
name: Release

on:
  push:
    tags: ["v*"]

permissions:
  id-token: write

jobs:
  build:
    name: Build distribution
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: astral-sh/setup-uv@v4
        with:
          version: "latest"
      - run: uv build
      - uses: actions/upload-artifact@v4
        with:
          name: dist
          path: dist/

  publish:
    name: Publish to PyPI
    needs: build
    runs-on: ubuntu-latest
    environment: pypi
    steps:
      - uses: actions/download-artifact@v4
        with:
          name: dist
          path: dist/
      - uses: pypa/gh-action-pypi-publish@release/v1
```

### `.github/workflows/docs.yml`

Deploys to GitHub Pages on every push to `main`. Live at `https://synamine.github.io/synamine-core/` (or custom domain).

```yaml
name: Docs

on:
  push:
    branches: [main]

permissions:
  pages: write
  id-token: write

jobs:
  docs:
    name: Build & Deploy Docs
    runs-on: ubuntu-latest
    environment:
      name: github-pages
      url: ${{ steps.deployment.outputs.page_url }}
    steps:
      - uses: actions/checkout@v4
      - uses: astral-sh/setup-uv@v4
        with:
          version: "latest"
      - run: uv sync --group dev
      - run: uv run mkdocs build --strict
      - uses: actions/upload-pages-artifact@v3
        with:
          path: site/
      - id: deployment
        uses: actions/deploy-pages@v4
```

> **GitHub setup required**: Go to repo Settings > Pages > Source: "GitHub Actions".

### `mkdocs.yml`

```yaml
site_name: Synamine
site_description: AI-powered process mining for Python
site_url: https://synamine.github.io/synamine-core/
repo_url: https://github.com/synamine/synamine-core
repo_name: synamine/synamine-core

theme:
  name: material
  palette:
    - media: "(prefers-color-scheme: light)"
      scheme: default
      primary: deep purple
      accent: amber
      toggle:
        icon: material/brightness-7
        name: Switch to dark mode
    - media: "(prefers-color-scheme: dark)"
      scheme: slate
      primary: deep purple
      accent: amber
      toggle:
        icon: material/brightness-4
        name: Switch to light mode
  features:
    - navigation.instant
    - navigation.tabs
    - navigation.sections
    - navigation.expand
    - navigation.top
    - search.suggest
    - search.highlight
    - content.code.copy
    - content.code.annotate
  icon:
    repo: fontawesome/brands/github

markdown_extensions:
  - admonition
  - pymdownx.details
  - pymdownx.superfences
  - pymdownx.highlight:
      anchor_linenums: true
  - pymdownx.inlinehilite
  - pymdownx.snippets
  - pymdownx.tabbed:
      alternate_style: true
  - toc:
      permalink: true
  - attr_list
  - md_in_html

plugins:
  - search
  - mkdocstrings:
      default_handler: python
      handlers:
        python:
          paths: [src]
          options:
            show_source: true
            show_root_heading: true
            show_symbol_type_heading: true
            docstring_style: numpy
            members_order: source
            show_if_no_docstring: false
            signature_crossrefs: true
  - gen-files:
      scripts:
        - docs/gen_ref_pages.py
  - literate-nav:
      nav_file: SUMMARY.md

nav:
  - Home: index.md
  - Getting Started:
    - Installation: getting-started/installation.md
    - Quickstart: getting-started/quickstart.md
    - Concepts: getting-started/concepts.md
  - Guides:
    - Event Logs: guides/event-logs.md
    - Process Discovery: guides/discovery.md
    - Conformance Checking: guides/conformance.md
    - AI / ML: guides/ai-ml.md
    - AI / LLM: guides/ai-llm.md
  - API Reference: api/
  - Changelog: changelog.md
```

### `docs/gen_ref_pages.py`

Auto-generates API reference pages from source code:

```python
"""Generate API reference pages from docstrings."""
from pathlib import Path
import mkdocs_gen_files

nav = mkdocs_gen_files.Nav()
src = Path("src")

for path in sorted(src.rglob("*.py")):
    module_path = path.relative_to(src).with_suffix("")
    doc_path = path.relative_to(src).with_suffix(".md")
    full_doc_path = Path("api", doc_path)

    parts = tuple(module_path.parts)
    if parts[-1] == "__init__":
        parts = parts[:-1]
        doc_path = doc_path.with_name("index.md")
        full_doc_path = full_doc_path.with_name("index.md")
    elif parts[-1].startswith("_"):
        continue  # Skip private modules

    if not parts:
        continue

    nav[parts] = doc_path.as_posix()

    with mkdocs_gen_files.open(full_doc_path, "w") as fd:
        identifier = ".".join(parts)
        fd.write(f"::: {identifier}")

    mkdocs_gen_files.set_edit_path(full_doc_path, path)

with mkdocs_gen_files.open("api/SUMMARY.md", "w") as nav_file:
    nav_file.writelines(nav.build_literate_nav())
```

### `.pre-commit-config.yaml`

```yaml
repos:
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.5.0
    hooks:
      - id: ruff
        args: [--fix]
      - id: ruff-format
  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v4.6.0
    hooks:
      - id: trailing-whitespace
      - id: end-of-file-fixer
      - id: check-yaml
      - id: check-toml
      - id: check-added-large-files
        args: [--maxkb=500]
```

---

## 10. Phased Implementation Roadmap

### Phase 0: Scaffolding

**Goal**: Runnable project with CI, zero features.

1. Initialize with `uv init --lib`
2. Create the full directory tree with `__init__.py` files
3. Write `pyproject.toml`
4. Set up `.github/workflows/ci.yml`
5. Set up `.pre-commit-config.yaml`
6. Add `py.typed` marker
7. Write `src/synamine/__init__.py` with version only
8. Write `conftest.py` with basic fixtures
9. Add a single passing test (`test_version`)
10. Verify: `uv run pytest` passes, `uv run ruff check` passes, `uv run mypy` passes
11. Verify local installability: `pip install -e .` and `uv pip install -e .` both work
12. Confirm `python -c "import synamine; print(synamine.__version__)"` succeeds after install

**Deliverable**: Green CI on an empty-but-valid package. Locally installable via pip and uv.

### Phase 1: Core Data Models + IO

**Goal**: Users can load event logs, inspect them, and round-trip through formats.

1. Implement all model classes: `EventLog`, `EventLogSchema`, `Trace`, `Event`
2. Implement `PetriNet`, `ProcessTree`, `BpmnGraph`, `DirectlyFollowsGraph`, `OcelLog`
3. Implement `utils/constants.py`, `utils/validation.py`, `utils/dataframe.py`
4. Implement XES importer/exporter
5. Implement CSV importer/exporter
6. Implement Parquet importer/exporter
7. Implement high-level `read.py` and `write.py`
8. Write comprehensive tests for all models and IO
9. Add `tests/data/` with running-example test files

**Deliverable**: `synamine.read_xes("file.xes")` returns an `EventLog`. Round-trip tests pass.

### Phase 2: DFG + Variant Trie + Statistics + Filtering

**Goal**: Basic process analysis without full discovery algorithms. **This is the first usable milestone.**

1. Implement DFG discovery (`algo/discovery/dfg/`)
2. Implement `VariantTrie` model and `VariantTrie.from_log()` construction
3. Implement variant trie dendrogram visualization (matplotlib backend)
4. Implement DFG visualization (graphviz backend)
5. Implement all statistics modules (variants, activities, case duration, sojourn/service time)
6. Implement all filtering modules (activity, temporal, variant, path, attribute, performance)
7. Wire up high-level `stats.py`, `filter.py`, `discover_variant_trie()`, `view_variant_trie()`
8. Full test coverage for DFG, variant trie, stats, filtering

**Deliverable**: `synamine.discover_dfg(log)`, `synamine.discover_variant_trie(log)`, `synamine.view_variant_trie(trie)` (dendrogram), `synamine.get_variants(log)`, `synamine.filter_by_activity(log, ["A", "B"])` all work.

### Phase 3: Process Discovery Algorithms

**Goal**: Full discovery suite.

1. Implement Alpha Miner (classic) -> Petri nets
2. Implement Heuristic Miner -> Heuristic nets
3. Implement Inductive Miner (classic + infrequent) -> Process trees
4. Wire up `discover.py` with `algorithm=` dispatch
5. Implement conversion registry + key conversions (tree->petri, petri->bpmn, dfg->petri, hnet->petri)
6. Wire up `convert.py`
7. Tests for each algorithm with known expected outputs

**Deliverable**: `synamine.discover_petri_net(log, algorithm="inductive")` works end-to-end.

### Phase 4: Conformance Checking + Evaluation

**Goal**: Full conformance checking and model evaluation.

1. Implement token-based replay
2. Implement alignment-based conformance (A-star)
3. Implement fitness, precision, generalization evaluation
4. Wire up `conformance.py`
5. Tests with known conformance values

**Deliverable**: `synamine.check_alignments(log, net)` and `synamine.evaluate_fitness(log, net)` work.

### Phase 5: Visualization

**Goal**: Users can view and export process models.

1. Petri net visualization (graphviz)
2. DFG visualization
3. Process tree visualization
4. BPMN visualization
5. Dotted chart (matplotlib)
6. Wire up `viz.py`

**Deliverable**: `synamine.view_petri_net(net)` opens a rendered graph.

### Phase 6: Performance Analysis

**Goal**: Bottleneck detection and timing analysis.

1. Bottleneck detection
2. Cycle time analysis
3. Waiting time analysis
4. Performance map visualization

**Deliverable**: `synamine.get_sojourn_time(log)` and bottleneck detection work.

### Phase 7: OCEL 2.0 Support

**Goal**: First-class object-centric process mining.

1. OCEL JSON/XML/SQLite importers/exporters
2. OCEL flattening (OCEL -> traditional EventLog)
3. Wire up `read_ocel_*` / `write_ocel_*`

**Deliverable**: Full OCEL 2.0 round-trip.

### Phase 8: AI/ML Features

**Goal**: Sklearn-style ML on process data.

1. Trace encoding (one-hot, frequency, embedding-based)
2. Trace/variant clustering
3. Next-activity prediction
4. Remaining-time prediction
5. Outcome prediction
6. Anomaly detection
7. Wire up `ml.py`

**Deliverable**: `synamine.cluster_traces(log)`, `synamine.detect_anomalies(log)` work.

### Phase 9: AI/LLM Features

**Goal**: Natural language interface to process mining.

1. LLM provider protocol + OpenAI/Anthropic/Ollama providers
2. Process context builder (log -> structured text for LLM)
3. Natural language querying (`ask()`)
4. Model description (`describe()`)
5. LLM-assisted analysis (`analyze()`)
6. Wire up `llm.py`
7. Tests with mock providers

**Deliverable**: `synamine.ask(log, "What are the most common bottlenecks?")` works.

### Phase 10: Polish & Release

**Goal**: Production-ready 0.1.0, published on PyPI.

1. Comprehensive README with badges, quickstart, install instructions (`pip install synamine` / `uv add synamine`)
2. CONTRIBUTING.md
3. MkDocs Material documentation with auto-generated API reference (mkdocstrings)
4. Getting-started guides
5. Benchmarks + optimize hot paths
6. Configure PyPI trusted publishing (GitHub Actions OIDC -> PyPI, no API tokens needed)
7. Set up release workflow: `git tag v0.1.0 && git push --tags` triggers build + publish to PyPI
8. Verify end-to-end: after publish, `pip install synamine` and `uv add synamine` work from a clean environment
9. Tag and release v0.1.0

**Deliverable**: `pip install synamine` and `uv add synamine` work for anyone, worldwide.

---

## Process Mining Concepts Reference

### Core Algorithms

| Algorithm | Input | Output | Key Idea |
|---|---|---|---|
| Alpha Miner | Event log | Petri net | Derives causality/parallel/choice from directly-follows |
| Heuristic Miner | Event log | Heuristic net | Frequency-based, handles noise better than Alpha |
| Inductive Miner | Event log | Process tree | Recursively finds cuts (sequence, XOR, parallel, loop) |
| DFG Discovery | Event log | DFG | Directly-follows relations with frequencies |

### Conformance Metrics

| Metric | Description | Range |
|---|---|---|
| Fitness | How much log behavior can the model replay? | 0.0 - 1.0 |
| Precision | How much extra behavior does the model allow? | 0.0 - 1.0 |
| Generalization | Does the model generalize beyond observed behavior? | 0.0 - 1.0 |
| Simplicity | Structural complexity of the model | 0.0 - 1.0 |

### Key Formats

| Format | Standard | Used For |
|---|---|---|
| XES | IEEE 1849 | Event logs (XML-based, rich metadata) |
| CSV | N/A | Event logs (simple, universal) |
| Parquet | Apache | Event logs (columnar, fast, compressed) |
| PNML | ISO/IEC 15909 | Petri nets |
| BPMN 2.0 | OMG | Business process models |
| OCEL 2.0 | ocel-standard.org | Object-centric event logs |
