"""
synamine: AI-powered process mining for Python.

    import synamine
    log = synamine.read_xes("log.xes")
    net = synamine.discover_petri_net(log, algorithm="inductive")
    synamine.view_petri_net(net)
"""

from synamine._version import __version__
from synamine.models.log import Event, EventLog, EventLogSchema, Trace

__all__ = [
    "Event",
    "EventLog",
    "EventLogSchema",
    "Trace",
    "__version__",
]
