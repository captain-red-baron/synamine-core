import pandas as pd

import synamine
from synamine.models.log import EventLog, EventLogSchema


def _make_log() -> EventLog:
    df = pd.DataFrame(
        {
            "case_id": ["1", "1", "1", "2", "2", "2"],
            "activity": ["A", "B", "C", "A", "D", "C"],
            "timestamp": pd.to_datetime(
                [
                    "2024-01-01 10:00",
                    "2024-01-01 11:00",
                    "2024-01-01 12:00",
                    "2024-01-02 10:00",
                    "2024-01-02 11:00",
                    "2024-01-02 12:00",
                ]
            ),
        }
    )
    return EventLog(df, EventLogSchema())


class TestActivityFilter:
    def test_keeps_cases_with_activity(self):
        filtered = synamine.filter_by_activity(_make_log(), activities=["B"])
        assert filtered.num_cases == 1

    def test_exclude_mode(self):
        filtered = synamine.filter_by_activity(_make_log(), activities=["D"], exclude=True)
        assert filtered.num_cases == 1

    def test_preserves_all_events_in_case(self):
        filtered = synamine.filter_by_activity(_make_log(), activities=["B"])
        assert filtered.num_events == 3

    def test_multiple_activities(self):
        filtered = synamine.filter_by_activity(_make_log(), activities=["B", "D"])
        assert filtered.num_cases == 2

    def test_no_match_returns_empty(self):
        filtered = synamine.filter_by_activity(_make_log(), activities=["Z"])
        assert filtered.num_cases == 0
        assert filtered.num_events == 0

    def test_exclude_all_returns_empty(self):
        filtered = synamine.filter_by_activity(_make_log(), activities=["A"], exclude=True)
        assert filtered.num_cases == 0
