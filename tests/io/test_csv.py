import tempfile
from pathlib import Path

import pandas as pd

import synamine
from synamine.models.log import EventLog

DATA_DIR = Path(__file__).parent.parent / "data"


class TestCsvImport:
    def test_read_csv_default_columns(self):
        log = synamine.read_csv(DATA_DIR / "running_example.csv")
        assert isinstance(log, EventLog)
        assert log.num_cases > 0
        assert log.num_events > 0

    def test_read_csv_case_count(self):
        log = synamine.read_csv(DATA_DIR / "running_example.csv")
        assert log.num_cases == 10

    def test_read_csv_custom_columns(self):
        df = pd.DataFrame(
            {
                "order_id": ["1", "1", "2", "2"],
                "step": ["A", "B", "A", "C"],
                "ts": [
                    "2024-01-01 10:00",
                    "2024-01-01 11:00",
                    "2024-01-02 10:00",
                    "2024-01-02 11:00",
                ],
            }
        )
        with tempfile.NamedTemporaryFile(suffix=".csv", delete=False) as f:
            df.to_csv(f.name, index=False)
            log = synamine.read_csv(
                f.name, case_id="order_id", activity="step", timestamp="ts"
            )
        assert log.num_cases == 2
        assert log.schema.case_id == "order_id"

    def test_read_csv_preserves_extra_columns(self):
        df = pd.DataFrame(
            {
                "case_id": ["1", "1"],
                "activity": ["A", "B"],
                "timestamp": ["2024-01-01 10:00", "2024-01-01 11:00"],
                "resource": ["Alice", "Bob"],
            }
        )
        with tempfile.NamedTemporaryFile(suffix=".csv", delete=False) as f:
            df.to_csv(f.name, index=False)
            log = synamine.read_csv(f.name)
        assert "resource" in log.df.columns

    def test_read_csv_timestamps_parsed(self):
        log = synamine.read_csv(DATA_DIR / "running_example.csv")
        assert pd.api.types.is_datetime64_any_dtype(log.df["timestamp"])

    def test_read_csv_activities(self):
        log = synamine.read_csv(DATA_DIR / "running_example.csv")
        assert "Register Request" in log.activities
        assert "Decide" in log.activities


class TestCsvExport:
    def test_write_read_roundtrip(self, sample_log):
        with tempfile.NamedTemporaryFile(suffix=".csv", delete=False) as f:
            synamine.write_csv(sample_log, f.name)
            log2 = synamine.read_csv(f.name)
        assert log2.num_cases == sample_log.num_cases
        assert log2.num_events == sample_log.num_events
        assert set(log2.activities) == set(sample_log.activities)

    def test_write_creates_valid_csv(self, sample_log):
        with tempfile.NamedTemporaryFile(suffix=".csv", delete=False) as f:
            synamine.write_csv(sample_log, f.name)
            df = pd.read_csv(f.name)
        assert len(df) == sample_log.num_events
        assert "case_id" in df.columns
        assert "activity" in df.columns
        assert "timestamp" in df.columns

    def test_roundtrip_running_example(self):
        log = synamine.read_csv(DATA_DIR / "running_example.csv")
        with tempfile.NamedTemporaryFile(suffix=".csv", delete=False) as f:
            synamine.write_csv(log, f.name)
            log2 = synamine.read_csv(f.name)
        assert log2.num_cases == log.num_cases
        assert set(log2.activities) == set(log.activities)
