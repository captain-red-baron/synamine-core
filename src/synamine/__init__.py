"""
synamine: AI-powered process mining for Python.

    import synamine
    log = synamine.read_xes("log.xes")
    net = synamine.discover_petri_net(log, algorithm="inductive")
    synamine.view_petri_net(net)
"""

from synamine._version import __version__
from synamine.models.dfg import DirectlyFollowsGraph
from synamine.models.log import Event, EventLog, EventLogSchema, Trace
from synamine.models.petri_net import Marking, PetriNet
from synamine.models.variant_trie import VariantTrie
from synamine.read import read_csv, read_xes
from synamine.write import write_csv, write_xes

__all__ = [
    "DirectlyFollowsGraph",
    "Event",
    "EventLog",
    "EventLogSchema",
    "Marking",
    "PetriNet",
    "Trace",
    "VariantTrie",
    "__version__",
    "read_csv",
    "read_xes",
    "write_csv",
    "write_xes",
]
