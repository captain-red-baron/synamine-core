"""DFG visualization using graphviz."""

from __future__ import annotations

import tempfile
from pathlib import Path
from typing import TYPE_CHECKING

from synamine.visualization._common import infer_format

if TYPE_CHECKING:
    from synamine.models.dfg import DirectlyFollowsGraph


def _build_dot(dfg: DirectlyFollowsGraph) -> str:
    """Build a DOT string from a DFG."""
    lines = [
        "digraph DFG {",
        "    rankdir=LR;",
        "    node [shape=box, style=filled, fillcolor=lightskyblue];",
    ]

    # Find max edge weight for scaling
    max_weight = max(dfg.edges.values()) if dfg.edges else 1

    # Add start node
    if dfg.start_activities:
        lines.append(
            '    __start [label="", shape=circle, style=filled, fillcolor=green, width=0.3];'
        )
        for act, count in dfg.start_activities.items():
            lines.append(f'    __start -> "{act}" [label="{count}"];')

    # Add end node
    if dfg.end_activities:
        lines.append(
            '    __end [label="", shape=doublecircle, style=filled, fillcolor=orange, width=0.3];'
        )
        for act, count in dfg.end_activities.items():
            lines.append(f'    "{act}" -> __end [label="{count}"];')

    # Add edges
    for (src, tgt), count in sorted(dfg.edges.items()):
        penwidth = max(1.0, 4.0 * count / max_weight)
        lines.append(f'    "{src}" -> "{tgt}" [label="{count}", penwidth={penwidth:.1f}];')

    lines.append("}")
    return "\n".join(lines)


def render_dfg_dot(dfg: DirectlyFollowsGraph) -> str:
    """Get DOT source for the DFG."""
    return _build_dot(dfg)


def save_dfg(dfg: DirectlyFollowsGraph, path: str) -> None:
    """Save DFG visualization to file."""
    import graphviz

    fmt = infer_format(path)
    dot_source = _build_dot(dfg)

    g = graphviz.Source(dot_source)
    # graphviz render returns the output path
    with tempfile.TemporaryDirectory() as tmpdir:
        output = g.render(filename="dfg", directory=tmpdir, format=fmt, cleanup=True)
        Path(path).write_bytes(Path(output).read_bytes())


def render_dfg_svg(dfg: DirectlyFollowsGraph) -> str:
    """Render DFG to SVG string."""
    import graphviz

    dot_source = _build_dot(dfg)
    g = graphviz.Source(dot_source)
    return g.pipe(format="svg").decode("utf-8")


def render_dfg_png(dfg: DirectlyFollowsGraph) -> bytes:
    """Render DFG to PNG bytes."""
    import graphviz

    dot_source = _build_dot(dfg)
    g = graphviz.Source(dot_source)
    return g.pipe(format="png")
