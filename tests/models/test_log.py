import pandas as pd
import pytest

from synamine.models.log import Event, EventLog, EventLogSchema, Trace


class TestEventLogSchema:
    def test_default_schema(self):
        schema = EventLogSchema()
        assert schema.case_id == "case_id"
        assert schema.activity == "activity"
        assert schema.timestamp == "timestamp"

    def test_custom_schema(self):
        schema = EventLogSchema(case_id="order_id", activity="step", timestamp="ts")
        assert schema.case_id == "order_id"

    def test_schema_is_frozen(self):
        schema = EventLogSchema()
        with pytest.raises(AttributeError):
            schema.case_id = "other"  # type: ignore[misc]


class TestEvent:
    def test_event_creation(self):
        from datetime import datetime

        e = Event(activity="A", timestamp=datetime(2024, 1, 1))
        assert e.activity == "A"

    def test_event_is_frozen(self):
        from datetime import datetime

        e = Event(activity="A", timestamp=datetime(2024, 1, 1))
        with pytest.raises(AttributeError):
            e.activity = "B"  # type: ignore[misc]

    def test_event_with_resource(self):
        from datetime import datetime

        e = Event(activity="A", timestamp=datetime(2024, 1, 1), resource="Alice")
        assert e.resource == "Alice"

    def test_event_with_attributes(self):
        from datetime import datetime

        e = Event(activity="A", timestamp=datetime(2024, 1, 1), attributes={"cost": 100})
        assert e.attributes["cost"] == 100


class TestTrace:
    def test_trace_activities(self):
        from datetime import datetime

        events = (
            Event(activity="A", timestamp=datetime(2024, 1, 1, 10)),
            Event(activity="B", timestamp=datetime(2024, 1, 1, 11)),
            Event(activity="C", timestamp=datetime(2024, 1, 1, 12)),
        )
        trace = Trace(case_id="1", events=events)
        assert trace.activities == ("A", "B", "C")
        assert len(trace) == 3

    def test_trace_duration(self):
        from datetime import datetime

        events = (
            Event(activity="A", timestamp=datetime(2024, 1, 1, 10, 0)),
            Event(activity="B", timestamp=datetime(2024, 1, 1, 11, 0)),
        )
        trace = Trace(case_id="1", events=events)
        assert trace.duration == 3600.0

    def test_trace_single_event_duration(self):
        from datetime import datetime

        events = (Event(activity="A", timestamp=datetime(2024, 1, 1, 10, 0)),)
        trace = Trace(case_id="1", events=events)
        assert trace.duration is None

    def test_trace_iteration(self):
        from datetime import datetime

        events = (
            Event(activity="A", timestamp=datetime(2024, 1, 1, 10)),
            Event(activity="B", timestamp=datetime(2024, 1, 1, 11)),
        )
        trace = Trace(case_id="1", events=events)
        assert list(trace) == list(events)


class TestEventLog:
    def test_create_from_dataframe(self, sample_df):
        log = EventLog(sample_df, EventLogSchema())
        assert log.num_cases == 2
        assert log.num_events == 7

    def test_missing_column_raises(self):
        df = pd.DataFrame({"x": [1], "y": [2]})
        with pytest.raises(ValueError, match="Missing required columns"):
            EventLog(df, EventLogSchema())

    def test_activities_property(self, sample_df):
        log = EventLog(sample_df, EventLogSchema())
        assert set(log.activities) == {"A", "B", "C", "D"}

    def test_iteration_yields_traces(self, sample_df):
        log = EventLog(sample_df, EventLogSchema())
        traces = list(log)
        assert len(traces) == 2
        assert all(isinstance(t, Trace) for t in traces)

    def test_len_returns_case_count(self, sample_df):
        log = EventLog(sample_df, EventLogSchema())
        assert len(log) == 2

    def test_to_dataframe_returns_copy(self, sample_df):
        log = EventLog(sample_df, EventLogSchema())
        df = log.to_dataframe()
        df.drop(df.index, inplace=True)
        assert log.num_events == 7

    def test_repr(self, sample_df):
        log = EventLog(sample_df, EventLogSchema())
        r = repr(log)
        assert "cases=2" in r
        assert "events=7" in r

    def test_timestamp_auto_parsing(self):
        df = pd.DataFrame(
            {
                "case_id": ["1", "1"],
                "activity": ["A", "B"],
                "timestamp": ["2024-01-01 10:00", "2024-01-01 11:00"],
            }
        )
        log = EventLog(df, EventLogSchema())
        assert pd.api.types.is_datetime64_any_dtype(log.df["timestamp"])

    def test_schema_property(self, sample_df):
        schema = EventLogSchema()
        log = EventLog(sample_df, schema)
        assert log.schema == schema

    def test_column_properties(self, sample_df):
        log = EventLog(sample_df, EventLogSchema())
        assert log.case_id_column == "case_id"
        assert log.activity_column == "activity"
        assert log.timestamp_column == "timestamp"

    def test_df_property_returns_internal(self, sample_df):
        log = EventLog(sample_df, EventLogSchema())
        assert log.df is log.df  # same object reference
        assert len(log.df) == 7
