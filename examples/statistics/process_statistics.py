"""
Process Statistics -- Explore a log with statistics and chart visualizations.

Uses the Sepsis Cases event log to demonstrate all statistics functions
and chart visualizations available in synamine.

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

# ── 2. Basic statistics ──────────────────────────────────────────────────────
print("=" * 60)
print("BASIC STATISTICS")
print("=" * 60)
print()

# Activity frequencies
activities = synamine.get_activities(log)
print("Activity frequencies:")
for act, count in sorted(activities.items(), key=lambda x: x[1], reverse=True):
    print(f"  {act:<30} {count:>6}")
print()

# Start/end activities
start_acts = synamine.get_start_activities(log)
end_acts = synamine.get_end_activities(log)
print(f"Start activities: {len(start_acts)} distinct")
for act, count in sorted(start_acts.items(), key=lambda x: x[1], reverse=True)[:5]:
    print(f"  {act:<30} {count:>6} cases")
print()
print(f"End activities: {len(end_acts)} distinct")
for act, count in sorted(end_acts.items(), key=lambda x: x[1], reverse=True)[:5]:
    print(f"  {act:<30} {count:>6} cases")
print()

# Top variants
variants = synamine.get_variants(log)
print(f"Unique variants: {len(variants)}")
print("Top 5 variants:")
for variant, count in sorted(variants.items(), key=lambda x: x[1], reverse=True)[:5]:
    pct = count / log.num_cases * 100
    short = " -> ".join(variant)
    print(f"  [{count:>4} cases, {pct:5.1f}%] {short}")
print()

# ── 3. Case statistics ───────────────────────────────────────────────────────
print("=" * 60)
print("CASE STATISTICS")
print("=" * 60)
print()

# Case lengths
case_lengths = synamine.get_case_lengths(log)
lengths = list(case_lengths.values())
print("Case lengths (events per case):")
print(f"  Min:    {min(lengths)}")
print(f"  Max:    {max(lengths)}")
print(f"  Mean:   {sum(lengths) / len(lengths):.1f}")
print()

# Case durations
case_durations = synamine.get_case_durations(log)
durations_hours = [d / 3600 for d in case_durations.values()]
print("Case durations:")
print(f"  Min:    {min(durations_hours):.1f} hours")
print(f"  Max:    {max(durations_hours):.1f} hours")
print(f"  Mean:   {sum(durations_hours) / len(durations_hours):.1f} hours")
print()

# ── 4. Activity durations (sojourn times) ────────────────────────────────────
print("=" * 60)
print("ACTIVITY DURATIONS (SOJOURN TIMES)")
print("=" * 60)
print()
print("Time from each activity to the next event in the same case.")
print()

activity_durations = synamine.get_activity_durations(log)
print(f"  {'Activity':<30} {'Mean':>10} {'Median':>10} {'Min':>10} {'Max':>10}")
print(f"  {'-' * 30} {'-' * 10} {'-' * 10} {'-' * 10} {'-' * 10}")
for act, stats in sorted(activity_durations.items()):
    mean_h = stats["mean"] / 3600
    median_h = stats["median"] / 3600
    min_h = stats["min"] / 3600
    max_h = stats["max"] / 3600
    print(f"  {act:<30} {mean_h:>9.1f}h {median_h:>9.1f}h {min_h:>9.1f}h {max_h:>9.1f}h")
print()

# ── 5. Waiting times ─────────────────────────────────────────────────────────
print("=" * 60)
print("WAITING TIMES")
print("=" * 60)
print()

waiting_times = synamine.get_waiting_times(log)
wt_hours = [w / 3600 for w in waiting_times]
print(f"  Total inter-event gaps: {len(waiting_times)}")
print(f"  Min:    {min(wt_hours):.2f} hours")
print(f"  Max:    {max(wt_hours):.1f} hours")
print(f"  Mean:   {sum(wt_hours) / len(wt_hours):.1f} hours")
print()

# ── 6. Rework ────────────────────────────────────────────────────────────────
print("=" * 60)
print("REWORK ANALYSIS")
print("=" * 60)
print()
print("Activities that appear more than once in the same case:")
print()

rework = synamine.get_rework(log)
if rework:
    for act, count in sorted(rework.items(), key=lambda x: x[1], reverse=True):
        pct = count / log.num_cases * 100
        print(f"  {act:<30} {count:>4} cases ({pct:.1f}%)")
else:
    print("  No rework detected.")
print()

# ── 7. Save chart visualizations ─────────────────────────────────────────────
print("=" * 60)
print("CHART VISUALIZATIONS")
print("=" * 60)
print()

charts = [
    ("activity_frequencies.png", lambda: synamine.plot_activity_frequencies(log, path=str(OUTPUT_DIR / "activity_frequencies.png"))),
    ("case_durations.png", lambda: synamine.plot_case_durations(log, path=str(OUTPUT_DIR / "case_durations.png"))),
    ("case_lengths.png", lambda: synamine.plot_case_lengths(log, path=str(OUTPUT_DIR / "case_lengths.png"))),
    ("start_end_activities.png", lambda: synamine.plot_start_end_activities(log, path=str(OUTPUT_DIR / "start_end_activities.png"))),
    ("variant_frequencies.png", lambda: synamine.plot_variant_frequencies(log, path=str(OUTPUT_DIR / "variant_frequencies.png"), top_k=10)),
    ("cases_over_time.png", lambda: synamine.plot_cases_over_time(log, path=str(OUTPUT_DIR / "cases_over_time.png"), freq="W")),
]

for name, save_fn in charts:
    print(f"  Saving {name} ...")
    save_fn()

print()
print(f"Done! Check {OUTPUT_DIR}/ for all charts.")
