"""
synamine: AI-powered process mining for Python.

    import synamine
    log = synamine.read_xes("log.xes")
    net = synamine.discover_petri_net(log, algorithm="inductive")
    synamine.view_petri_net(net)
"""

from synamine._version import __version__
from synamine.models.log import Event, EventLog, EventLogSchema, Trace
from synamine.read import read_csv
from synamine.write import write_csv

__all__ = [
    "Event",
    "EventLog",
    "EventLogSchema",
    "Trace",
    "__version__",
    "read_csv",
    "write_csv",
]
