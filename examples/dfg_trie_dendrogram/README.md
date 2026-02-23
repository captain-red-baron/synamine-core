# DFG & Variant Trie Dendrogram

This example loads the **Sepsis Cases** event log and uses synamine to discover
and visualize a Directly-Follows Graph (DFG) and a Variant Trie dendrogram.

## Dataset

Uses `examples/data/sepsis_cases.xes` (shared across examples).

> Mannhardt, F. (2016). *Sepsis Cases - Event Log*. 4TU.ResearchData. Dataset.
> https://doi.org/10.4121/uuid:915d2bfb-7e84-49ad-a286-dc35f063a460

## Running the example

```bash
# From the repository root
uv run python examples/dfg_trie_dendrogram/dfg_trie_dendrogram.py
```

This will:

1. Load the XES event log
2. Print basic statistics (cases, events, activities, variants)
3. Discover a full DFG and save it as `output/sepsis_dfg.png` and `output/sepsis_dfg.svg`
4. Discover a noise-filtered DFG (`noise_threshold=0.1`) and save it as `output/sepsis_dfg_filtered.png`
5. Discover a variant trie, prune rare variants, and save it as `output/sepsis_variant_trie.png`

## Output

| File | Description |
|------|-------------|
| `sepsis_dfg.png` / `.svg` | Full DFG with all 116 edges |
| `sepsis_dfg_filtered.png` | Noise-filtered DFG (21 edges) -- much more readable |
| `sepsis_variant_trie.png` | Variant trie dendrogram (pruned to variants with >= 15 cases) |

All visualizations are saved to `examples/dfg_trie_dendrogram/output/`.
