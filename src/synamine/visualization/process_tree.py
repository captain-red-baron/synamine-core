"""Process Tree visualization using graphviz."""

from __future__ import annotations

import tempfile
from pathlib import Path
from typing import TYPE_CHECKING

from synamine.visualization._common import infer_format

if TYPE_CHECKING:
    from synamine.models.process_tree import ProcessTree


def _build_dot(tree: ProcessTree) -> str:
    """Build a DOT string from a Process Tree."""
    lines = [
        "digraph ProcessTree {",
        "    rankdir=TB;",
        '    graph [fontname="Helvetica", fontsize=10];',
        '    node [fontname="Helvetica", fontsize=10];',
        '    edge [fontname="Helvetica", fontsize=9];',
    ]

    _counter = [0]

    def _add_node(node: ProcessTree) -> str:
        node_id = f"n{_counter[0]}"
        _counter[0] += 1

        if node.is_leaf:
            if node.is_tau:
                # Tau leaf: small gray circle
                lines.append(
                    f"    {node_id} [shape=circle, style=filled, "
                    f'fillcolor=lightgray, label="\u03c4", width=0.3, '
                    f"fontsize=10];"
                )
            else:
                # Activity leaf: blue box
                label = node.label or ""
                lines.append(
                    f"    {node_id} [shape=box, style=filled, "
                    f'fillcolor=lightskyblue, label="{label}"];'
                )
        else:
            # Operator node: circle with operator symbol
            op_label = str(node.operator) if node.operator else "?"
            lines.append(
                f"    {node_id} [shape=circle, style=filled, "
                f'fillcolor=lightyellow, label="{op_label}", '
                f"width=0.4, fixedsize=true];"
            )
            for child in node.children:
                child_id = _add_node(child)
                lines.append(f"    {node_id} -> {child_id};")

        return node_id

    _add_node(tree)
    lines.append("}")
    return "\n".join(lines)


def render_process_tree_dot(tree: ProcessTree) -> str:
    """Get DOT source for the Process Tree."""
    return _build_dot(tree)


def save_process_tree(tree: ProcessTree, path: str) -> None:
    """Save Process Tree visualization to file."""
    import graphviz

    fmt = infer_format(path)
    dot_source = _build_dot(tree)

    g = graphviz.Source(dot_source)
    with tempfile.TemporaryDirectory() as tmpdir:
        output = g.render(filename="process_tree", directory=tmpdir, format=fmt, cleanup=True)
        Path(path).write_bytes(Path(output).read_bytes())


def render_process_tree_svg(tree: ProcessTree) -> str:
    """Render Process Tree to SVG string."""
    import graphviz

    dot_source = _build_dot(tree)
    g = graphviz.Source(dot_source)
    return g.pipe(format="svg").decode("utf-8")


def render_process_tree_png(tree: ProcessTree) -> bytes:
    """Render Process Tree to PNG bytes."""
    import graphviz

    dot_source = _build_dot(tree)
    g = graphviz.Source(dot_source)
    return g.pipe(format="png")
