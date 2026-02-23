"""Tests for new statistics: case lengths, activity durations, waiting times, rework, resources."""

import pandas as pd

import synamine
from synamine.models.log import EventLog, EventLogSchema


def _make_log() -> EventLog:
    """3 cases, 9 events, 1-hour gaps."""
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


def _make_log_with_resources() -> EventLog:
    """Log with resource column."""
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
            "resource": [
                "Alice",
                "Bob",
                "Charlie",
                "Alice",
                "Bob",
                "Charlie",
                "Alice",
                "Bob",
                "Alice",
            ],
        }
    )
    return EventLog(df, EventLogSchema(resource="resource"))


def _make_rework_log() -> EventLog:
    """Log where case 1 has activity A repeated."""
    df = pd.DataFrame(
        {
            "case_id": ["1", "1", "1", "1", "2", "2", "2"],
            "activity": ["A", "B", "A", "C", "A", "B", "C"],
            "timestamp": pd.to_datetime(
                [
                    "2024-01-01 10:00",
                    "2024-01-01 11:00",
                    "2024-01-01 12:00",
                    "2024-01-01 13:00",
                    "2024-01-02 10:00",
                    "2024-01-02 11:00",
                    "2024-01-02 12:00",
                ]
            ),
        }
    )
    return EventLog(df, EventLogSchema())


class TestCaseLengths:
    def test_values(self):
        result = synamine.get_case_lengths(_make_log())
        assert result["1"] == 3
        assert result["2"] == 3
        assert result["3"] == 3

    def test_keys(self):
        result = synamine.get_case_lengths(_make_log())
        assert set(result.keys()) == {"1", "2", "3"}


class TestActivityDurations:
    def test_keys(self):
        result = synamine.get_activity_durations(_make_log())
        # A and B have "next" events; C and D are last in their cases
        assert "A" in result
        assert "B" in result

    def test_mean_values(self):
        result = synamine.get_activity_durations(_make_log())
        # 1-hour gaps => 3600 seconds
        assert result["A"]["mean"] == 3600.0
        assert result["B"]["mean"] == 3600.0

    def test_fields_present(self):
        result = synamine.get_activity_durations(_make_log())
        for fields in result.values():
            assert set(fields.keys()) == {"mean", "median", "min", "max", "stdev"}

    def test_excludes_last_activity(self):
        result = synamine.get_activity_durations(_make_log())
        # C is last in cases 1,2; D is last in case 3 -- neither has a "next" event
        assert "C" not in result
        assert "D" not in result


class TestWaitingTimes:
    def test_count(self):
        result = synamine.get_waiting_times(_make_log())
        # 3 cases x 2 gaps each = 6
        assert len(result) == 6

    def test_values(self):
        result = synamine.get_waiting_times(_make_log())
        assert all(v == 3600.0 for v in result)


class TestRework:
    def test_no_rework(self):
        result = synamine.get_rework(_make_log())
        assert result == {}

    def test_with_rework(self):
        result = synamine.get_rework(_make_rework_log())
        assert result == {"A": 1}


class TestResourceWorkload:
    def test_counts(self):
        result = synamine.get_resource_workload(_make_log_with_resources())
        assert result is not None
        assert result["Alice"] == 4
        assert result["Bob"] == 3
        assert result["Charlie"] == 2

    def test_no_resource_returns_none(self):
        result = synamine.get_resource_workload(_make_log())
        assert result is None


class TestResourceActivityMatrix:
    def test_spot_check(self):
        result = synamine.get_resource_activity_matrix(_make_log_with_resources())
        assert result is not None
        assert result["Alice"]["A"] == 3

    def test_no_resource_returns_none(self):
        result = synamine.get_resource_activity_matrix(_make_log())
        assert result is None
