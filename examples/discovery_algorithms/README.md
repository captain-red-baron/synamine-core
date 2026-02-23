# Discovery Algorithms -- Comparison Example

This example demonstrates all three discovery algorithms and the DFG-to-Petri-Net
conversion utility using the Sepsis Cases event log.

## Algorithms

| Algorithm | Output | Key Idea |
|-----------|--------|----------|
| **Alpha Miner** | Petri Net | Footprint matrix from ordering relations (causality, parallelism, choice) |
| **Heuristic Miner** | Petri Net | Frequency-based dependency measure, noise-tolerant |
| **Inductive Miner** | Process Tree | Recursive activity partitioning via cut detection (sequence, XOR, parallel, loop) |
| **DFG-to-Petri-Net** | Petri Net | Structural conversion of any DFG |

## Running the example

```bash
# From the repository root
uv run python examples/discovery_algorithms/discover.py
```

## What it shows

1. **Alpha Miner** -- discovers a Petri Net from log ordering relations
2. **Heuristic Miner** -- discovers a Petri Net with configurable noise filtering
   (compares default vs. strict `dependency_threshold`)
3. **Inductive Miner** -- discovers a Process Tree, with and without noise filtering
4. **DFG-to-Petri-Net conversion** -- converts a DFG to a Petri Net, with and
   without noise-filtered DFG
5. **Comparison table** -- side-by-side model sizes across all algorithms
