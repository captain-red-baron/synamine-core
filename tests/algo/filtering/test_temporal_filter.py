from datetime import datetime

import pandas as pd

import synamine
from synamine.models.log import EventLog, EventLogSchema


def _make_log() -> EventLog:
    df = pd.DataFrame(
        {
            "case_id": ["1", "1", "2", "2", "3", "3"],
            "activity": ["A", "B", "A", "B", "A", "B"],
            "timestamp": pd.to_datetime(
                [
                    "2024-01-01 10:00",
                    "2024-01-01 11:00",
                    "2024-01-15 10:00",
                    "2024-01-15 11:00",
                    "2024-02-01 10:00",
                    "2024-02-01 11:00",
                ]
            ),
        }
    )
    return EventLog(df, EventLogSchema())


class TestTemporalFilter:
    def test_filter_by_timeframe(self):
        filtered = synamine.filter_by_timeframe(
            _make_log(), start=datetime(2024, 1, 10), end=datetime(2024, 1, 20)
        )
        assert filtered.num_cases == 1

    def test_filter_start_only(self):
        filtered = synamine.filter_by_timeframe(_make_log(), start=datetime(2024, 1, 10))
        assert filtered.num_cases == 2

    def test_filter_end_only(self):
        filtered = synamine.filter_by_timeframe(_make_log(), end=datetime(2024, 1, 20))
        assert filtered.num_cases == 2

    def test_no_filter_returns_all(self):
        filtered = synamine.filter_by_timeframe(_make_log())
        assert filtered.num_cases == 3

    def test_tight_range_excludes_all(self):
        filtered = synamine.filter_by_timeframe(
            _make_log(),
            start=datetime(2024, 3, 1),
            end=datetime(2024, 3, 31),
        )
        assert filtered.num_cases == 0
