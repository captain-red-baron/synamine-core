import pandas as pd

import synamine
from synamine.models.dfg import DirectlyFollowsGraph
from synamine.models.log import EventLog, EventLogSchema


def _make_log() -> EventLog:
    df = pd.DataFrame(
        {
            "case_id": ["1", "1", "1", "2", "2", "2", "3", "3"],
            "activity": ["A", "B", "C", "A", "B", "C", "A", "C"],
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
                ]
            ),
        }
    )
    return EventLog(df, EventLogSchema())


class TestDfgDiscovery:
    def test_returns_dfg(self):
        assert isinstance(synamine.discover_dfg(_make_log()), DirectlyFollowsGraph)

    def test_edges(self):
        dfg = synamine.discover_dfg(_make_log())
        assert dfg.edges[("A", "B")] == 2
        assert dfg.edges[("B", "C")] == 2
        assert dfg.edges[("A", "C")] == 1

    def test_start_activities(self):
        dfg = synamine.discover_dfg(_make_log())
        assert dfg.start_activities["A"] == 3

    def test_end_activities(self):
        dfg = synamine.discover_dfg(_make_log())
        assert dfg.end_activities["C"] == 3

    def test_activities(self):
        dfg = synamine.discover_dfg(_make_log())
        assert dfg.activities == {"A", "B", "C"}

    def test_single_event_case(self):
        df = pd.DataFrame(
            {
                "case_id": ["1"],
                "activity": ["A"],
                "timestamp": pd.to_datetime(["2024-01-01 10:00"]),
            }
        )
        log = EventLog(df, EventLogSchema())
        dfg = synamine.discover_dfg(log)
        assert dfg.start_activities == {"A": 1}
        assert dfg.end_activities == {"A": 1}
        assert dfg.edges == {}

    def test_from_low_level_api(self):
        from synamine.algo.discovery.dfg import DfgConfig, apply

        log = _make_log()
        dfg = apply(log, DfgConfig())
        assert isinstance(dfg, DirectlyFollowsGraph)
        assert len(dfg.edges) > 0
