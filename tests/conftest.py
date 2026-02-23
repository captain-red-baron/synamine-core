"""Shared test fixtures for synamine test suite."""

from pathlib import Path

import pandas as pd
import pytest

from synamine.models.log import EventLog, EventLogSchema

DATA_DIR = Path(__file__).parent / "data"


@pytest.fixture
def sample_df() -> pd.DataFrame:
    """A minimal event log DataFrame for testing."""
    return pd.DataFrame(
        {
            "case_id": ["1", "1", "1", "2", "2", "2", "2"],
            "activity": ["A", "B", "C", "A", "B", "D", "C"],
            "timestamp": pd.to_datetime(
                [
                    "2024-01-01 10:00",
                    "2024-01-01 11:00",
                    "2024-01-01 12:00",
                    "2024-01-02 10:00",
                    "2024-01-02 11:00",
                    "2024-01-02 12:00",
                    "2024-01-02 13:00",
                ]
            ),
        }
    )


@pytest.fixture
def sample_log(sample_df: pd.DataFrame) -> EventLog:
    return EventLog(sample_df, EventLogSchema())


@pytest.fixture
def sample_xes_path() -> Path:
    return DATA_DIR / "running_example.xes"
