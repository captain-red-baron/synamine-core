import pandas as pd

import synamine
from synamine.models.log import EventLog, EventLogSchema


def _make_log() -> EventLog:
    df = pd.DataFrame(
        {
            "case_id": ["1", "1", "1", "2", "2", "2", "3", "3", "3"],
            "activity": ["A", "B", "C", "A", "B", "C", "A", "B", "D"],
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
                ]
            ),
        }
    )
    return EventLog(df, EventLogSchema())


class TestStatistics:
    def test_get_variants(self):
        variants = synamine.get_variants(_make_log())
        assert variants[("A", "B", "C")] == 2
        assert variants[("A", "B", "D")] == 1

    def test_get_variants_count(self):
        variants = synamine.get_variants(_make_log())
        assert len(variants) == 2

    def test_get_activities(self):
        activities = synamine.get_activities(_make_log())
        assert activities["A"] == 3
        assert activities["B"] == 3

    def test_get_activities_all_present(self):
        activities = synamine.get_activities(_make_log())
        assert set(activities.keys()) == {"A", "B", "C", "D"}

    def test_get_start_activities(self):
        assert synamine.get_start_activities(_make_log()) == {"A": 3}

    def test_get_end_activities(self):
        end = synamine.get_end_activities(_make_log())
        assert end["C"] == 2
        assert end["D"] == 1

    def test_get_case_durations(self):
        durations = synamine.get_case_durations(_make_log())
        assert len(durations) == 3
        for duration in durations.values():
            assert duration == 7200.0  # 2 hours

    def test_get_case_durations_keys(self):
        durations = synamine.get_case_durations(_make_log())
        assert set(durations.keys()) == {"1", "2", "3"}
