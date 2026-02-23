"""Convert a Directly-Follows Graph to a Petri Net."""

from __future__ import annotations

from typing import TYPE_CHECKING

from synamine.models.dfg import DirectlyFollowsGraph
from synamine.models.petri_net import Marking, PetriNet

if TYPE_CHECKING:
    from synamine.models.petri_net import Transition


def convert(dfg: DirectlyFollowsGraph) -> PetriNet:
    """Convert a DFG to a Petri Net.

    Parameters
    ----------
    dfg : DirectlyFollowsGraph
        The directly-follows graph to convert.

    Returns
    -------
    PetriNet
        A Petri Net with one transition per activity, one place per DFG edge,
        plus source and sink places with initial/final markings.
    """
    net = PetriNet(name="dfg_to_petri_net")

    # Handle empty DFG
    if not dfg.activities:
        source = net.add_place("p_source")
        sink = net.add_place("p_sink")
        net.initial_marking = Marking(tokens={source: 1})
        net.final_marking = Marking(tokens={sink: 1})
        return net

    # Step 1: One transition per activity
    transitions: dict[str, Transition] = {}
    for activity in dfg.activities:
        t = net.add_transition(name=activity, label=activity)
        transitions[activity] = t

    # Step 2: One place per DFG edge, with arcs
    for src, tgt in dfg.edges:
        p = net.add_place(f"p_{src}_{tgt}")
        net.add_arc(transitions[src], p)
        net.add_arc(p, transitions[tgt])

    # Step 3: Source place with arcs to start activity transitions
    source = net.add_place("p_source")
    for activity in dfg.start_activities:
        if activity in transitions:
            net.add_arc(source, transitions[activity])

    # Step 4: Sink place with arcs from end activity transitions
    sink = net.add_place("p_sink")
    for activity in dfg.end_activities:
        if activity in transitions:
            net.add_arc(transitions[activity], sink)

    # Step 5: Set markings
    net.initial_marking = Marking(tokens={source: 1})
    net.final_marking = Marking(tokens={sink: 1})

    return net
