# Sepsis Cases -- Process Mining Example

This example loads the **Sepsis Cases** event log and uses synamine to discover
and visualize a Directly-Follows Graph (DFG).

## Dataset

**Sepsis Cases - Event Log**

> Mannhardt, F. (2016). *Sepsis Cases - Event Log*. 4TU.ResearchData. Dataset.
> https://doi.org/10.4121/uuid:915d2bfb-7e84-49ad-a286-dc35f063a460

The event log contains 1,050 cases with 15,214 events recorded for 16 different
activities at a Dutch hospital. It traces the pathways of patients admitted to
the emergency room with symptoms of sepsis.

## Running the example

```bash
# From the repository root
uv run python examples/sepsis_cases/dfg_trie_dendrogram.py
```

This will:

1. Load the XES event log
2. Print basic statistics (cases, events, activities, variants)
3. Discover a DFG
4. Save the DFG as `output/sepsis_dfg.png` and `output/sepsis_dfg.svg`
5. Discover a variant trie and save it as `output/sepsis_variant_trie.png`

## Output

The generated visualizations are saved to `examples/sepsis_cases/output/`.
