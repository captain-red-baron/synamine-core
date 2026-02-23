"""
Sepsis Cases -- Discover and visualize a DFG with synamine.

Dataset:
    Mannhardt, F. (2016). Sepsis Cases - Event Log. 4TU.ResearchData.
    https://doi.org/10.4121/uuid:915d2bfb-7e84-49ad-a286-dc35f063a460
"""

from pathlib import Path

import synamine

# ── Paths ────────────────────────────────────────────────────────────────────
HERE = Path(__file__).parent
DATA_PATH = HERE.parent / "data" / "sepsis_cases.xes"
OUTPUT_DIR = HERE / "output"
OUTPUT_DIR.mkdir(exist_ok=True)

# ── 1. Load the event log ────────────────────────────────────────────────────
print("Loading Sepsis Cases event log...")
log = synamine.read_xes(DATA_PATH)

print(f"  Cases:      {log.num_cases}")
print(f"  Events:     {log.num_events}")
print(f"  Activities: {len(log.activities)}")
print()

# ── 2. Statistics ────────────────────────────────────────────────────────────
variants = synamine.get_variants(log)
print(f"  Unique variants: {len(variants)}")

start_acts = synamine.get_start_activities(log)
end_acts = synamine.get_end_activities(log)
print(f"  Start activities: {start_acts}")
print(f"  End activities:   {end_acts}")
print()

# Show top 5 variants
print("  Top 5 variants:")
for variant, count in sorted(variants.items(), key=lambda x: x[1], reverse=True)[:5]:
    pct = count / log.num_cases * 100
    short = " -> ".join(variant)
    print(f"    [{count:>4} cases, {pct:5.1f}%] {short}")
print()

# ── 3. Discover DFG ─────────────────────────────────────────────────────────
print("Discovering DFG...")
dfg = synamine.discover_dfg(log)
print(f"  Edges: {len(dfg.edges)}")
print()

# ── 4. Save DFG visualizations ──────────────────────────────────────────────
dfg_png = OUTPUT_DIR / "sepsis_dfg.png"
dfg_svg = OUTPUT_DIR / "sepsis_dfg.svg"

print(f"Saving DFG to {dfg_png} ...")
synamine.save_visualization(dfg, str(dfg_png))

print(f"Saving DFG to {dfg_svg} ...")
synamine.save_visualization(dfg, str(dfg_svg))
print()

# ── 4b. Noise-filtered DFG ───────────────────────────────────────────────────
print("Discovering noise-filtered DFG (noise_threshold=0.1)...")
dfg_filtered = synamine.discover_dfg(log, noise_threshold=0.1)
print(f"  Edges: {len(dfg_filtered.edges)} (was {len(dfg.edges)} unfiltered)")

dfg_filtered_png = OUTPUT_DIR / "sepsis_dfg_filtered.png"
print(f"Saving filtered DFG to {dfg_filtered_png} ...")
synamine.save_visualization(dfg_filtered, str(dfg_filtered_png))
print()

# ── 5. Discover and save Variant Trie ────────────────────────────────────────
print("Discovering variant trie...")
trie = synamine.discover_variant_trie(log)
print(f"  All variants: {trie.num_variants}")
trie = trie.prune(min_count=15)
print(f"  After pruning (min 15 cases): {trie.num_variants}")

trie_png = OUTPUT_DIR / "sepsis_variant_trie.png"
print(f"Saving variant trie to {trie_png} ...")
synamine.save_visualization(trie, str(trie_png))
print()

print("Done! Check the output/ folder for visualizations.")
