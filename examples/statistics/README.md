# Process Statistics

This example loads the **Sepsis Cases** event log and demonstrates all statistics
functions and chart visualizations available in synamine.

## Dataset

Uses `examples/data/sepsis_cases.xes` (shared across examples).

> Mannhardt, F. (2016). *Sepsis Cases - Event Log*. 4TU.ResearchData. Dataset.
> https://doi.org/10.4121/uuid:915d2bfb-7e84-49ad-a286-dc35f063a460

## Running the example

```bash
# From the repository root
uv run python examples/statistics/process_statistics.py
```

## What it shows

1. **Basic statistics** -- activity frequencies, start/end activities, top variants
2. **Case statistics** -- case lengths (events per case) and case durations
3. **Activity durations** -- sojourn times (mean, median, min, max) per activity
4. **Waiting times** -- inter-event duration distribution
5. **Rework analysis** -- activities that repeat within cases

## Output

| File | Chart Type | Description |
|------|-----------|-------------|
| `activity_frequencies.png` | Horizontal bar | Event count per activity |
| `case_durations.png` | Histogram | Case duration distribution (hours) |
| `case_lengths.png` | Histogram | Events per case distribution |
| `start_end_activities.png` | Grouped bar | Start vs end activity frequencies |
| `variant_frequencies.png` | Horizontal bar | Top 10 most common variants |
| `cases_over_time.png` | Line chart | Weekly case arrivals over time |

All charts are saved to `examples/statistics/output/`.
