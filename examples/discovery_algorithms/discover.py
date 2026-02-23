"""
Discovery Algorithms -- Compare Alpha Miner, Heuristic Miner, and Inductive Miner.

Uses the Sepsis Cases event log to demonstrate all three discovery algorithms
and the DFG-to-Petri-Net conversion utility.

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

# ── 2. Alpha Miner ───────────────────────────────────────────────────────────
print("=" * 60)
print("ALPHA MINER")
print("=" * 60)
print()
print("The Alpha Miner discovers a Petri Net by analyzing ordering")
print("relations between activities (causality, parallelism, choice).")
print()

pn_alpha = synamine.discover_petri_net(log, algorithm="alpha")

print(f"  Transitions: {len(pn_alpha.transitions)}")
print(f"  Places:      {len(pn_alpha.places)}")
print(f"  Arcs:        {len(pn_alpha.arcs)}")

# Show transitions
labels = sorted(t.label for t in pn_alpha.transitions if t.label)
print(f"  Activities:  {', '.join(labels)}")
print()

# ── 3. Heuristic Miner ───────────────────────────────────────────────────────
print("=" * 60)
print("HEURISTIC MINER")
print("=" * 60)
print()
print("The Heuristic Miner uses frequency-based dependency measures")
print("to handle noise. It's more robust than the Alpha Miner.")
print()

# Default thresholds
pn_heuristic = synamine.discover_petri_net(log, algorithm="heuristic")

print("  Default thresholds (dependency=0.5):")
print(f"    Transitions: {len(pn_heuristic.transitions)}")
print(f"    Places:      {len(pn_heuristic.places)}")
print(f"    Arcs:        {len(pn_heuristic.arcs)}")
print()

# High threshold -- filters more aggressively
pn_strict = synamine.discover_petri_net(
    log, algorithm="heuristic", dependency_threshold=0.8
)

print("  Strict thresholds (dependency=0.8):")
print(f"    Transitions: {len(pn_strict.transitions)}")
print(f"    Places:      {len(pn_strict.places)}")
print(f"    Arcs:        {len(pn_strict.arcs)}")
print()

# ── 4. Inductive Miner ───────────────────────────────────────────────────────
print("=" * 60)
print("INDUCTIVE MINER")
print("=" * 60)
print()
print("The Inductive Miner discovers a Process Tree by recursively")
print("partitioning activities. It guarantees a sound model.")
print()

pt = synamine.discover_process_tree(log)

leaf_labels = sorted(leaf.label for leaf in pt.leaves() if leaf.label)
tau_count = sum(1 for leaf in pt.leaves() if leaf.is_tau)

print(f"  Root operator: {pt.operator.value if pt.operator else 'leaf'}")
print(f"  Leaf nodes:    {len(leaf_labels)} activities + {tau_count} tau")
print(f"  Activities:    {', '.join(leaf_labels)}")
print(f"  Tree:          {pt}")
print()

# With noise filtering
pt_filtered = synamine.discover_process_tree(log, noise_threshold=0.2)

leaf_filtered = sorted(leaf.label for leaf in pt_filtered.leaves() if leaf.label)
tau_filtered = sum(1 for leaf in pt_filtered.leaves() if leaf.is_tau)

print("  With noise_threshold=0.2:")
print(f"    Leaf nodes: {len(leaf_filtered)} activities + {tau_filtered} tau")
print(f"    Tree:       {pt_filtered}")
print()

# ── 5. DFG-to-Petri-Net Conversion ───────────────────────────────────────────
print("=" * 60)
print("DFG-TO-PETRI-NET CONVERSION")
print("=" * 60)
print()
print("Any DFG can be structurally converted to a Petri Net.")
print()

dfg = synamine.discover_dfg(log)
pn_from_dfg = synamine.convert_dfg_to_petri_net(dfg)

print(f"  DFG edges:       {len(dfg.edges)}")
print(f"  Petri Net:")
print(f"    Transitions:   {len(pn_from_dfg.transitions)}")
print(f"    Places:        {len(pn_from_dfg.places)}")
print(f"    Arcs:          {len(pn_from_dfg.arcs)}")
print()

# With noise-filtered DFG
dfg_filtered = synamine.discover_dfg(log, noise_threshold=0.1)
pn_from_dfg_filtered = synamine.convert_dfg_to_petri_net(dfg_filtered)

print(f"  Filtered DFG (noise_threshold=0.1):")
print(f"    DFG edges:     {len(dfg_filtered.edges)}")
print(f"    Transitions:   {len(pn_from_dfg_filtered.transitions)}")
print(f"    Places:        {len(pn_from_dfg_filtered.places)}")
print(f"    Arcs:          {len(pn_from_dfg_filtered.arcs)}")
print()

# ── 6. Comparison ─────────────────────────────────────────────────────────────
print("=" * 60)
print("COMPARISON")
print("=" * 60)
print()

alpha_acts = sorted(t.label for t in pn_alpha.transitions if t.label)
heuristic_acts = sorted(t.label for t in pn_heuristic.transitions if t.label)
tree_acts = sorted(leaf.label for leaf in pt.leaves() if leaf.label)

print(f"  {'Algorithm':<25} {'Transitions':>12} {'Places':>8} {'Arcs':>6}")
print(f"  {'-' * 25} {'-' * 12} {'-' * 8} {'-' * 6}")
print(f"  {'Alpha Miner':<25} {len(pn_alpha.transitions):>12} {len(pn_alpha.places):>8} {len(pn_alpha.arcs):>6}")
print(f"  {'Heuristic Miner':<25} {len(pn_heuristic.transitions):>12} {len(pn_heuristic.places):>8} {len(pn_heuristic.arcs):>6}")
print(f"  {'Heuristic (strict)':<25} {len(pn_strict.transitions):>12} {len(pn_strict.places):>8} {len(pn_strict.arcs):>6}")
print(f"  {'DFG Conversion':<25} {len(pn_from_dfg.transitions):>12} {len(pn_from_dfg.places):>8} {len(pn_from_dfg.arcs):>6}")
print(f"  {'DFG Conv. (filtered)':<25} {len(pn_from_dfg_filtered.transitions):>12} {len(pn_from_dfg_filtered.places):>8} {len(pn_from_dfg_filtered.arcs):>6}")
print()
print(f"  Inductive Miner: {len(tree_acts)} activities, {tau_count} tau leaves")
print()

# Activities discovered by each algorithm
print("  All algorithms discover the same activities:")
print(f"    Alpha:     {', '.join(alpha_acts)}")
print(f"    Heuristic: {', '.join(heuristic_acts)}")
print(f"    Inductive: {', '.join(tree_acts)}")
print()

# ── 7. Save Visualizations ────────────────────────────────────────────────────
print("=" * 60)
print("VISUALIZATIONS")
print("=" * 60)
print()

# Alpha Miner Petri Net
alpha_png = OUTPUT_DIR / "petri_net_alpha.png"
print(f"  Saving Alpha Miner Petri Net to {alpha_png} ...")
synamine.save_visualization(pn_alpha, str(alpha_png))

# Heuristic Miner Petri Net
heuristic_png = OUTPUT_DIR / "petri_net_heuristic.png"
print(f"  Saving Heuristic Miner Petri Net to {heuristic_png} ...")
synamine.save_visualization(pn_heuristic, str(heuristic_png))

# Process Tree
pt_png = OUTPUT_DIR / "process_tree.png"
print(f"  Saving Process Tree to {pt_png} ...")
synamine.save_visualization(pt, str(pt_png))

# Process Tree (filtered)
pt_filtered_png = OUTPUT_DIR / "process_tree_filtered.png"
print(f"  Saving Process Tree (filtered) to {pt_filtered_png} ...")
synamine.save_visualization(pt_filtered, str(pt_filtered_png))

# DFG-to-Petri-Net conversion (filtered for readability)
dfg_pn_png = OUTPUT_DIR / "petri_net_from_dfg.png"
print(f"  Saving DFG-to-Petri-Net to {dfg_pn_png} ...")
synamine.save_visualization(pn_from_dfg_filtered, str(dfg_pn_png))

print()
print(f"Done! Check {OUTPUT_DIR}/ for all visualizations.")
