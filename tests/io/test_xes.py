import tempfile
from pathlib import Path

import pandas as pd

import synamine
from synamine.models.log import EventLog

DATA_DIR = Path(__file__).parent.parent / "data"


class TestXesImport:
    def test_read_xes_returns_event_log(self):
        log = synamine.read_xes(DATA_DIR / "running_example.xes")
        assert isinstance(log, EventLog)
        assert log.num_cases > 0
        assert log.num_events > 0

    def test_read_xes_case_count(self):
        log = synamine.read_xes(DATA_DIR / "running_example.xes")
        assert log.num_cases == 10

    def test_read_xes_event_count(self):
        log = synamine.read_xes(DATA_DIR / "running_example.xes")
        assert log.num_events == 58  # matches CSV

    def test_read_xes_parses_activities(self):
        log = synamine.read_xes(DATA_DIR / "running_example.xes")
        assert len(log.activities) > 0
        assert "Register Request" in log.activities
        assert "Decide" in log.activities

    def test_read_xes_parses_timestamps(self):
        log = synamine.read_xes(DATA_DIR / "running_example.xes")
        assert pd.api.types.is_datetime64_any_dtype(log.df["timestamp"])

    def test_read_xes_parses_case_ids(self):
        log = synamine.read_xes(DATA_DIR / "running_example.xes")
        assert log.num_cases >= 2

    def test_read_xes_preserves_extra_attributes(self):
        log = synamine.read_xes(DATA_DIR / "running_example.xes")
        assert "case_id" in log.df.columns
        assert "activity" in log.df.columns
        assert "timestamp" in log.df.columns
        # XES file has org:resource
        assert "org:resource" in log.df.columns


class TestXesExport:
    def test_write_read_roundtrip(self):
        log = synamine.read_xes(DATA_DIR / "running_example.xes")
        with tempfile.NamedTemporaryFile(suffix=".xes", delete=False) as f:
            synamine.write_xes(log, f.name)
            log2 = synamine.read_xes(f.name)
        assert log2.num_cases == log.num_cases
        assert log2.num_events == log.num_events
        assert set(log2.activities) == set(log.activities)

    def test_exported_xes_is_valid_xml(self):
        log = synamine.read_xes(DATA_DIR / "running_example.xes")
        with tempfile.NamedTemporaryFile(suffix=".xes", delete=False) as f:
            synamine.write_xes(log, f.name)
            content = Path(f.name).read_text()
        assert "<?xml" in content or "<log" in content

    def test_csv_to_xes_roundtrip(self):
        log_csv = synamine.read_csv(DATA_DIR / "running_example.csv")
        with tempfile.NamedTemporaryFile(suffix=".xes", delete=False) as f:
            synamine.write_xes(log_csv, f.name)
            log_xes = synamine.read_xes(f.name)
        assert log_xes.num_cases == log_csv.num_cases
        assert set(log_xes.activities) == set(log_csv.activities)

    def test_exported_contains_traces(self):
        log = synamine.read_xes(DATA_DIR / "running_example.xes")
        with tempfile.NamedTemporaryFile(suffix=".xes", delete=False) as f:
            synamine.write_xes(log, f.name)
            content = Path(f.name).read_text()
        assert "<trace>" in content
        assert "<event>" in content
        assert 'key="concept:name"' in content
