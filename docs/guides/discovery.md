# Process Discovery

Process discovery algorithms take an event log and produce a process model that describes the observed behavior.

## Available algorithms

| Algorithm | Output | Key Idea |
|-----------|--------|----------|
| **Alpha Miner** | Petri Net | Footprint matrix from ordering relations (causality, parallelism, choice) |
| **Heuristic Miner** | Petri Net | Frequency-based dependency measure; noise-tolerant via `dependency_threshold` |
| **Inductive Miner** | Process Tree | Recursive activity partitioning via cut detection (sequence, XOR, parallel, loop) |
| **DFG Discovery** | Directly-Follows Graph | Direct succession counts between activities |
| **DFG-to-Petri-Net** | Petri Net | Structural conversion of any DFG into a Petri Net |

## DFG Discovery

The simplest form of process discovery. Counts how often one activity directly follows another:

```python
import synamine

log = synamine.read_xes("events.xes")
dfg = synamine.discover_dfg(log)

print(f"Activities: {len(dfg.activities)}")
print(f"Edges: {len(dfg.edges)}")
```

### Noise filtering

Use `noise_threshold` to remove infrequent edges. A threshold of `0.1` removes edges that appear in less than 10% of cases relative to the most frequent edge:

```python
dfg_filtered = synamine.discover_dfg(log, noise_threshold=0.1)
```

## Alpha Miner

Produces a Petri Net by analyzing ordering relations between activities (causality, parallelism, choice, unrelated):

```python
pn = synamine.discover_petri_net(log, algorithm="alpha")

print(f"Transitions: {len(pn.transitions)}")
print(f"Places: {len(pn.places)}")
print(f"Arcs: {len(pn.arcs)}")
```

!!! info
    The Alpha Miner assumes logs are complete and noise-free. For noisy real-world logs, consider the Heuristic Miner.

## Heuristic Miner

A noise-tolerant alternative that uses frequency-based dependency measures:

```python
pn = synamine.discover_petri_net(log, algorithm="heuristic")
```

### Configuration

```python
pn = synamine.discover_petri_net(
    log,
    algorithm="heuristic",
    dependency_threshold=0.5,   # minimum dependency score (default: 0.5)
    and_threshold=0.65,         # parallelism detection threshold
    loop_two_threshold=0.5,     # length-2 loop detection threshold
)
```

## Inductive Miner

Produces a **Process Tree** by recursively partitioning activities. Guarantees sound models (no deadlocks):

```python
pt = synamine.discover_process_tree(log)

print(f"Operator: {pt.operator}")
print(f"Children: {len(pt.children)}")
```

### Noise filtering

```python
pt = synamine.discover_process_tree(log, noise_threshold=0.2)
```

### Process Tree operators

| Operator | Symbol | Meaning |
|----------|--------|---------|
| `SEQUENCE` | `->` | Execute children in order |
| `XOR` | `X` | Execute exactly one child |
| `PARALLEL` | `+` | Execute all children in any order |
| `LOOP` | `*` | Execute first child, then optionally repeat via second child |

## DFG-to-Petri-Net Conversion

Convert any DFG into a Petri Net:

```python
dfg = synamine.discover_dfg(log)
pn = synamine.convert_dfg_to_petri_net(dfg)
```

## Variant Trie

A prefix tree of trace variants, useful for understanding the most common process paths:

```python
trie = synamine.discover_variant_trie(log)

# Prune rare variants
pruned = trie.prune(min_count=10)
```

See [Visualization](visualization.md) for rendering variant trie dendrograms.
