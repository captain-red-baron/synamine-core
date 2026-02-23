# Discovery Algorithms: Ralph Loop Prompt

You are iteratively implementing **discovery algorithms** for synamine-core, a process mining library.

## Rules

1. Read `requirements/DISCOVERY_ALGORITHMS.md` for the full specification -- it is the source of truth for algorithms, patterns, tests, and coding standards.
2. Check what already exists: run `uv run pytest tests/ -q` and inspect `src/synamine/__init__.py` to see current state.
3. Identify which phase to work on next (see below).
4. Implement ONLY that phase. Do not skip ahead.
5. Write/update tests for everything you implement. Tests are mandatory -- use the exact test specifications from the SOP.
6. After implementation, run `uv run pytest -x -v` and `uv run ruff check src/ tests/` -- fix any failures.
7. Run `uv run ruff format src/ tests/` to auto-format, then verify with `uv run ruff format --check src/ tests/`.
8. Commit your work with a descriptive message after all tests pass and linting is clean.
9. If ALL phases are complete and all tests pass, output `<promise>DISCOVERY COMPLETE</promise>`.

## How to Determine Current Phase

Check what exists and what tests pass. The phases are sequential -- find the first one that is NOT fully done (missing files, failing tests, or incomplete implementation).

Quick checks:
- Phase 1 done? `tests/algo/conversion/test_dfg_to_petri_net.py` exists and passes
- Phase 2 done? `tests/algo/discovery/test_alpha_miner.py` exists and passes
- Phase 3 done? `tests/algo/discovery/test_heuristic_miner.py` exists and passes
- Phase 4 done? `tests/algo/discovery/test_inductive_miner.py` exists and passes
- Phase 5 done? `tests/test_discover.py` has `test_discover_petri_net_alpha` and `tests/test_end_to_end.py` has `test_csv_to_petri_net_alpha`, all pass

---

## Phase 1: DFG-to-Petri-Net Conversion

**Create:**
- `src/synamine/algo/conversion/dfg_to_petri_net.py` -- `convert(dfg) -> PetriNet`
- `tests/algo/conversion/test_dfg_to_petri_net.py` -- 13 tests (see SOP "Tests: DFG-to-Petri-Net Conversion")

**Modify:**
- `src/synamine/algo/conversion/__init__.py` -- export `convert`
- `src/synamine/discover.py` -- add `convert_dfg_to_petri_net()` (lazy import pattern)
- `src/synamine/__init__.py` -- export `convert_dfg_to_petri_net`

**Algorithm (from SOP):**
1. Create PetriNet
2. One Transition per activity (`name=activity, label=activity`)
3. Each DFG edge `(A, B)`: Place `p_{A}_{B}` + arcs `A -> p -> B`
4. Source place `p_source` with arcs to start activity transitions
5. Sink place `p_sink` with arcs from end activity transitions
6. Initial marking `{p_source: 1}`, final marking `{p_sink: 1}`

**Pass criteria:** `uv run pytest tests/algo/conversion/ -v` -- all 13 tests pass.

---

## Phase 2: Alpha Miner

**Create:**
- `src/synamine/algo/discovery/alpha/_config.py` -- `AlphaConfig(DiscoveryConfig)`
- `src/synamine/algo/discovery/alpha/_algorithm.py` -- `apply(log, config) -> PetriNet`
- `tests/algo/discovery/test_alpha_miner.py` -- 16 tests (see SOP "Tests: Alpha Miner")

**Modify:**
- `src/synamine/algo/discovery/alpha/__init__.py` -- export `AlphaConfig, apply`
- `src/synamine/discover.py` -- add `discover_petri_net(log, *, algorithm="alpha", noise_threshold=0.0)`
- `src/synamine/__init__.py` -- export `discover_petri_net`

**Algorithm summary (full spec in SOP):**
1. Extract traces from log
2. Compute directly-follows relation
3. Derive ordering relations (causality, parallel, unrelated)
4. Find maximal pairs `(A, B)` -- sets of activities with valid causality/unrelatedness constraints
5. Build Petri Net: transitions for activities, places for maximal pairs, source/sink with markings
6. Optional noise filtering via `noise_threshold`

**Key test assertions:**
- Sequential A->B->C: 3 transitions, 4 places, 6 arcs
- Parallel A->(B||C)->D: 4 transitions, 6 places, B and C both reachable after A
- Single activity: 1 transition
- `algorithm="invalid"` raises `ValueError`

**Pass criteria:** `uv run pytest tests/algo/discovery/test_alpha_miner.py -v` -- all 16 tests pass.

---

## Phase 3: Heuristic Miner

**Create:**
- `src/synamine/algo/discovery/heuristic/_config.py` -- `HeuristicConfig(DiscoveryConfig)` with `dependency_threshold`, `and_threshold`, `loop_two_threshold`
- `src/synamine/algo/discovery/heuristic/_algorithm.py` -- `apply(log, config) -> PetriNet`
- `tests/algo/discovery/test_heuristic_miner.py` -- 17 tests (see SOP "Tests: Heuristic Miner")

**Modify:**
- `src/synamine/algo/discovery/heuristic/__init__.py` -- export `HeuristicConfig, apply`
- `src/synamine/discover.py` -- update `discover_petri_net` to support `algorithm="heuristic"` + new kwargs

**Algorithm summary (full spec in SOP):**
1. Build frequency tables (`df_count`, `start_count`, `end_count`, `loop_two`)
2. Compute dependency measure: `(|a>b| - |b>a|) / (|a>b| + |b>a| + 1)`
3. Build causal net: keep edges above `dependency_threshold`
4. Detect AND-splits/joins via `and_threshold`
5. Convert dependency graph to Petri Net (use DFG-to-Petri-Net conversion as simplified approach)

**Must expose for testing:**
- `_compute_dependency(count_ab, count_ba) -> float` -- dependency measure function
- `_compute_self_loop_dependency(count_aa) -> float` -- self-loop dependency

**Key test assertions:**
- `_compute_dependency(2, 0)` > 0.5 (strong causality)
- `_compute_dependency(1, 1)` == 0.0 (parallel)
- `_compute_self_loop_dependency(5)` == 5/6
- Noisy log: D filtered with default threshold, kept with threshold=0.0
- High threshold -> fewer arcs than low threshold

**Pass criteria:** `uv run pytest tests/algo/discovery/test_heuristic_miner.py -v` -- all 17 tests pass.

---

## Phase 4: Inductive Miner

**Create:**
- `src/synamine/algo/discovery/inductive/_config.py` -- `InductiveConfig(DiscoveryConfig)`
- `src/synamine/algo/discovery/inductive/_algorithm.py` -- `apply(log, config) -> ProcessTree`
- `tests/algo/discovery/test_inductive_miner.py` -- 22 tests (see SOP "Tests: Inductive Miner")

**Modify:**
- `src/synamine/algo/discovery/inductive/__init__.py` -- export `InductiveConfig, apply`
- `src/synamine/discover.py` -- add `discover_process_tree(log, *, noise_threshold=0.0)`
- `src/synamine/__init__.py` -- export `discover_process_tree`

**Algorithm summary (full spec in SOP):**
Recursive partitioning -- try cuts in order:
1. **XOR cut**: connected components in undirected DFG
2. **Sequence cut**: topological sort of strongly connected components
3. **Parallel cut**: remove bidirectional edges, check for disconnected components
4. **Loop cut**: body = start-connected activities, redo = remaining components
5. **Flower fallthrough**: `LOOP(XOR(all activities), tau)` if no cut found

**Key test assertions:**
- Sequential A->B->C: `SEQUENCE` root, children labels `["A", "B", "C"]`
- XOR A->(B xor C)->D: `SEQUENCE` root, contains `XOR` node with `{B, C}` children
- Parallel A->(B||C)->D: `SEQUENCE` root, contains `PARALLEL` node with `{B, C}` children
- Loop: tree contains `LOOP` operator with >= 2 children
- Single activity: leaf node with `label="A"`
- Flower: unstructured log -> `LOOP` at root, all activities as leaves
- Complex: contains both `PARALLEL` and `XOR` operators

**Pass criteria:** `uv run pytest tests/algo/discovery/test_inductive_miner.py -v` -- all 22 tests pass.

---

## Phase 5: Integration & Cleanup

**Modify:**
- `tests/test_discover.py` -- add 7 API tests (see SOP "Tests: High-Level API")
- `tests/test_end_to_end.py` -- add 9 integration tests (see SOP "Tests: End-to-End Integration")
- `README.md` -- update Discovery section with new algorithms

**Test additions to `tests/test_discover.py`:**
- `test_discover_petri_net_alpha`
- `test_discover_petri_net_heuristic`
- `test_discover_petri_net_default_is_alpha`
- `test_discover_process_tree`
- `test_discover_process_tree_noise_threshold`
- `test_convert_dfg_to_petri_net`
- `test_invalid_algorithm_raises`

**Test additions to `tests/test_end_to_end.py`:**
- `test_csv_to_petri_net_alpha`
- `test_csv_to_petri_net_heuristic`
- `test_csv_to_process_tree`
- `test_xes_to_petri_net`
- `test_xes_to_process_tree`
- `test_dfg_to_petri_net_conversion`
- `test_filter_then_discover_petri_net`
- `test_filter_then_discover_process_tree`
- `test_all_algorithms_same_activities`

**Pass criteria:**
- `uv run pytest tests/ -v` -- ALL tests pass (existing 193+ new)
- `uv run ruff check src/ tests/` -- clean
- `uv run ruff format --check src/ tests/` -- clean
- Commit with: `feat: discovery algorithms -- alpha miner, heuristic miner, inductive miner, DFG-to-Petri-Net conversion`

---

## Coding Standards (from SOP)

- `from __future__ import annotations` at top of every file
- Module-level docstring (single sentence, imperative)
- `@dataclass(frozen=True, slots=True)` for all config classes
- Type annotations on all function signatures
- Docstring with Parameters/Returns for public functions
- No external dependencies -- pure Python + pandas for log access
- Use `--` not `--` (EN DASH) in docstrings (ruff RUF002)
- Use `strict=True` in all `zip()` calls (ruff B905)
- Imports sorted (ruff I001)
- Lazy imports in `discover.py` functions (inside function body)

## Critical Patterns

**Config:** extends `DiscoveryConfig` from `synamine.algo.discovery._base`
**Algorithm:** `apply(log: EventLog, config: XConfig | None = None) -> Model`
**Package init:** re-exports `Config` and `apply`
**High-level API:** `discover.py` function with keyword-only params, lazy import, delegates to `apply()`
**Exports:** added to `__init__.py` `__all__` in alphabetical order

## Final Check

When ALL 5 phases are complete:
1. `uv run pytest -v --tb=short` -- every test passes
2. `uv run ruff check src/ tests/` -- clean
3. `uv run ruff format --check src/ tests/` -- clean
4. Verify:
   ```python
   import synamine
   log = synamine.read_csv("tests/data/running_example.csv")
   pn_alpha = synamine.discover_petri_net(log, algorithm="alpha")
   pn_heuristic = synamine.discover_petri_net(log, algorithm="heuristic")
   pt = synamine.discover_process_tree(log)
   pn_from_dfg = synamine.convert_dfg_to_petri_net(synamine.discover_dfg(log))
   ```
5. Output: `<promise>DISCOVERY COMPLETE</promise>`
