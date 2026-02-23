"""Tests for chart visualizations."""

import tempfile
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.figure import Figure

import synamine
from synamine.models.log import EventLog, EventLogSchema


def _make_log() -> EventLog:
    """10 events across 3 cases with resources."""
    df = pd.DataFrame(
        {
            "case_id": ["1", "1", "1", "2", "2", "2", "3", "3", "3", "3"],
            "activity": ["A", "B", "C", "A", "B", "C", "A", "B", "D", "C"],
            "timestamp": pd.to_datetime(
                [
                    "2024-01-01 10:00",
                    "2024-01-01 11:00",
                    "2024-01-01 12:00",
                    "2024-01-02 10:00",
                    "2024-01-02 11:00",
                    "2024-01-02 12:00",
                    "2024-01-03 10:00",
                    "2024-01-03 11:00",
                    "2024-01-03 12:00",
                    "2024-01-03 13:00",
                ]
            ),
        }
    )
    return EventLog(df, EventLogSchema())


class TestPlotActivityFrequencies:
    def test_returns_figure(self):
        fig = synamine.plot_activity_frequencies(_make_log())
        assert isinstance(fig, Figure)
        plt.close(fig)

    def test_save_png(self):
        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
            synamine.plot_activity_frequencies(_make_log(), path=f.name)
            assert Path(f.name).stat().st_size > 0

    def test_returns_none_on_save(self):
        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
            result = synamine.plot_activity_frequencies(_make_log(), path=f.name)
            assert result is None


class TestPlotCaseDurations:
    def test_returns_figure(self):
        fig = synamine.plot_case_durations(_make_log())
        assert isinstance(fig, Figure)
        plt.close(fig)

    def test_save_png(self):
        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
            synamine.plot_case_durations(_make_log(), path=f.name)
            assert Path(f.name).stat().st_size > 0

    def test_returns_none_on_save(self):
        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
            result = synamine.plot_case_durations(_make_log(), path=f.name)
            assert result is None


class TestPlotCaseLengths:
    def test_returns_figure(self):
        fig = synamine.plot_case_lengths(_make_log())
        assert isinstance(fig, Figure)
        plt.close(fig)

    def test_save_png(self):
        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
            synamine.plot_case_lengths(_make_log(), path=f.name)
            assert Path(f.name).stat().st_size > 0

    def test_returns_none_on_save(self):
        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
            result = synamine.plot_case_lengths(_make_log(), path=f.name)
            assert result is None


class TestPlotStartEndActivities:
    def test_returns_figure(self):
        fig = synamine.plot_start_end_activities(_make_log())
        assert isinstance(fig, Figure)
        plt.close(fig)

    def test_save_png(self):
        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
            synamine.plot_start_end_activities(_make_log(), path=f.name)
            assert Path(f.name).stat().st_size > 0

    def test_has_legend(self):
        fig = synamine.plot_start_end_activities(_make_log())
        ax = fig.axes[0]
        legend = ax.get_legend()
        assert legend is not None
        plt.close(fig)


class TestPlotVariantFrequencies:
    def test_returns_figure(self):
        fig = synamine.plot_variant_frequencies(_make_log())
        assert isinstance(fig, Figure)
        plt.close(fig)

    def test_save_png(self):
        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
            synamine.plot_variant_frequencies(_make_log(), path=f.name)
            assert Path(f.name).stat().st_size > 0

    def test_top_k(self):
        fig = synamine.plot_variant_frequencies(_make_log(), top_k=2)
        ax = fig.axes[0]
        # Should have at most 2 bars
        assert len(ax.patches) <= 2
        plt.close(fig)


class TestPlotCasesOverTime:
    def test_returns_figure(self):
        fig = synamine.plot_cases_over_time(_make_log())
        assert isinstance(fig, Figure)
        plt.close(fig)

    def test_save_png(self):
        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
            synamine.plot_cases_over_time(_make_log(), path=f.name)
            assert Path(f.name).stat().st_size > 0

    def test_daily_freq(self):
        fig = synamine.plot_cases_over_time(_make_log(), freq="D")
        assert isinstance(fig, Figure)
        plt.close(fig)
