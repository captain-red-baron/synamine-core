import pandas as pd

import synamine
from synamine.models.log import EventLog, EventLogSchema


def _make_log() -> EventLog:
    df = pd.DataFrame(
        {
            "case_id": ["1", "1", "1", "2", "2", "2", "3", "3", "3", "4", "4", "4"],
            "activity": [
                "A",
                "B",
                "C",
                "A",
                "B",
                "C",
                "A",
                "B",
                "D",
                "A",
                "C",
                "D",
            ],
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
                    "2024-01-04 10:00",
                    "2024-01-04 11:00",
                    "2024-01-04 12:00",
                ]
            ),
        }
    )
    return EventLog(df, EventLogSchema())


class TestVariantFilter:
    def test_top_k(self):
        filtered = synamine.filter_by_variant(_make_log(), top_k=1)
        assert filtered.num_cases == 2

    def test_specific_variant(self):
        filtered = synamine.filter_by_variant(_make_log(), variants=[("A", "B", "D")])
        assert filtered.num_cases == 1

    def test_multiple_specific_variants(self):
        filtered = synamine.filter_by_variant(
            _make_log(), variants=[("A", "B", "C"), ("A", "B", "D")]
        )
        assert filtered.num_cases == 3

    def test_no_args_returns_original(self):
        log = _make_log()
        filtered = synamine.filter_by_variant(log)
        assert filtered.num_cases == log.num_cases

    def test_nonexistent_variant_returns_empty(self):
        filtered = synamine.filter_by_variant(_make_log(), variants=[("X", "Y", "Z")])
        assert filtered.num_cases == 0
