"""Petri Net visualization using graphviz."""

from __future__ import annotations

import tempfile
from pathlib import Path
from typing import TYPE_CHECKING

from synamine.visualization._common import infer_format

if TYPE_CHECKING:
    from synamine.models.petri_net import PetriNet


def _build_dot(net: PetriNet) -> str:
    """Build a DOT string from a Petri Net."""
    lines = [
        "digraph PetriNet {",
        "    rankdir=LR;",
        '    graph [fontname="Helvetica", fontsize=10];',
        '    node [fontname="Helvetica", fontsize=10];',
        '    edge [fontname="Helvetica", fontsize=9];',
    ]

    # Places: circles
    for place in sorted(net.places, key=lambda p: p.name):
        # Check if place is in initial or final marking
        initial_tokens = net.initial_marking[place]
        final_tokens = net.final_marking[place]

        if initial_tokens > 0:
            # Initial marking place: green filled
            label = f"{initial_tokens}" if initial_tokens > 1 else ""
            lines.append(
                f'    "{place.name}" [shape=circle, style=filled, '
                f'fillcolor=palegreen, label="{label}", width=0.4];'
            )
        elif final_tokens > 0:
            # Final marking place: orange double circle
            lines.append(
                f'    "{place.name}" [shape=doublecircle, style=filled, '
                f'fillcolor=lightsalmon, label="", width=0.35];'
            )
        else:
            lines.append(
                f'    "{place.name}" [shape=circle, style=filled, '
                f'fillcolor=white, label="", width=0.35];'
            )

    # Transitions: boxes
    for trans in sorted(net.transitions, key=lambda t: t.name):
        if trans.is_silent:
            # Silent transition: thin black bar
            lines.append(
                f'    "{trans.name}" [shape=box, style=filled, '
                f'fillcolor=black, label="", width=0.15, height=0.5];'
            )
        else:
            lines.append(
                f'    "{trans.name}" [shape=box, style=filled, '
                f'fillcolor=lightskyblue, label="{trans.label}"];'
            )

    # Arcs
    for arc in sorted(net.arcs, key=lambda a: (a.source.name, a.target.name)):
        weight_label = f' [label="{arc.weight}"]' if arc.weight > 1 else ""
        lines.append(f'    "{arc.source.name}" -> "{arc.target.name}"{weight_label};')

    lines.append("}")
    return "\n".join(lines)


def render_petri_net_dot(net: PetriNet) -> str:
    """Get DOT source for the Petri Net."""
    return _build_dot(net)


def save_petri_net(net: PetriNet, path: str) -> None:
    """Save Petri Net visualization to file."""
    import graphviz

    fmt = infer_format(path)
    dot_source = _build_dot(net)

    g = graphviz.Source(dot_source)
    with tempfile.TemporaryDirectory() as tmpdir:
        output = g.render(filename="petri_net", directory=tmpdir, format=fmt, cleanup=True)
        Path(path).write_bytes(Path(output).read_bytes())


def render_petri_net_svg(net: PetriNet) -> str:
    """Render Petri Net to SVG string."""
    import graphviz

    dot_source = _build_dot(net)
    g = graphviz.Source(dot_source)
    return g.pipe(format="svg").decode("utf-8")


def render_petri_net_png(net: PetriNet) -> bytes:
    """Render Petri Net to PNG bytes."""
    import graphviz

    dot_source = _build_dot(net)
    g = graphviz.Source(dot_source)
    return g.pipe(format="png")
