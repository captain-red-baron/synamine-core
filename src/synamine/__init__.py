"""
synamine: AI-powered process mining for Python.

    import synamine
    log = synamine.read_xes("log.xes")
    net = synamine.discover_petri_net(log, algorithm="inductive")
    synamine.view_petri_net(net)
"""

from synamine._version import __version__
from synamine.discover import (
    convert_dfg_to_petri_net,
    discover_dfg,
    discover_petri_net,
    discover_process_tree,
    discover_variant_trie,
)
from synamine.filter import filter_by_activity, filter_by_timeframe, filter_by_variant
from synamine.models.bpmn import BpmnGraph
from synamine.models.dfg import DirectlyFollowsGraph
from synamine.models.log import Event, EventLog, EventLogSchema, Trace
from synamine.models.petri_net import Marking, PetriNet
from synamine.models.process_tree import Operator, ProcessTree
from synamine.models.variant_trie import VariantTrie
from synamine.read import read_csv, read_dataframe, read_xes
from synamine.stats import (
    get_activities,
    get_activity_durations,
    get_case_durations,
    get_case_lengths,
    get_end_activities,
    get_resource_activity_matrix,
    get_resource_workload,
    get_rework,
    get_start_activities,
    get_variants,
    get_waiting_times,
)
from synamine.viz import (
    plot_activity_frequencies,
    plot_case_durations,
    plot_case_lengths,
    plot_cases_over_time,
    plot_start_end_activities,
    plot_variant_frequencies,
    save_visualization,
    view_dfg,
    view_petri_net,
    view_process_tree,
    view_variant_trie,
)
from synamine.write import write_csv, write_xes

__all__ = [
    "BpmnGraph",
    "DirectlyFollowsGraph",
    "Event",
    "EventLog",
    "EventLogSchema",
    "Marking",
    "Operator",
    "PetriNet",
    "ProcessTree",
    "Trace",
    "VariantTrie",
    "__version__",
    "convert_dfg_to_petri_net",
    "discover_dfg",
    "discover_petri_net",
    "discover_process_tree",
    "discover_variant_trie",
    "filter_by_activity",
    "filter_by_timeframe",
    "filter_by_variant",
    "get_activities",
    "get_activity_durations",
    "get_case_durations",
    "get_case_lengths",
    "get_end_activities",
    "get_resource_activity_matrix",
    "get_resource_workload",
    "get_rework",
    "get_start_activities",
    "get_variants",
    "get_waiting_times",
    "plot_activity_frequencies",
    "plot_case_durations",
    "plot_case_lengths",
    "plot_cases_over_time",
    "plot_start_end_activities",
    "plot_variant_frequencies",
    "read_csv",
    "read_dataframe",
    "read_xes",
    "save_visualization",
    "view_dfg",
    "view_petri_net",
    "view_process_tree",
    "view_variant_trie",
    "write_csv",
    "write_xes",
]
