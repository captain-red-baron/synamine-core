"""Variant trie dendrogram visualization using matplotlib."""

from __future__ import annotations

import io
from typing import TYPE_CHECKING

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from synamine.visualization._common import infer_format

if TYPE_CHECKING:
    from matplotlib.axes import Axes

    from synamine.models.variant_trie import VariantTrie, VariantTrieNode


def _layout_tree(
    node: VariantTrieNode,
    x: float,
    y: float,
    width: float,
    depth: int,
    positions: dict,
    edges: list,
    labels: dict,
    colors: dict,
    root_count: int,
    y_step: float = 1.0,
) -> None:
    """Compute positions for tree layout recursively."""
    positions[id(node)] = (x, y)

    if node.is_root:
        labels[id(node)] = f"ROOT ({node.count})"
    else:
        labels[id(node)] = f"{node.activity} ({node.count})"

    intensity = node.count / root_count if root_count > 0 else 0.0
    colors[id(node)] = intensity

    children = list(node.children.values())
    if not children:
        return

    total_count = sum(c.count for c in children)
    if total_count == 0:
        total_count = len(children)

    current_x = x - width / 2
    for child in children:
        proportion = child.count / total_count if total_count > 0 else 1 / len(children)
        child_width = width * proportion
        child_x = current_x + child_width / 2

        edges.append((id(node), id(child), child.count))
        _layout_tree(
            child,
            child_x,
            y - y_step,
            child_width,
            depth + 1,
            positions,
            edges,
            labels,
            colors,
            root_count,
            y_step,
        )
        current_x += child_width


def render_variant_trie(trie: VariantTrie, ax: Axes | None = None) -> Axes:
    """Render a variant trie as a dendrogram on a matplotlib Axes."""
    if ax is None:
        _, ax = plt.subplots(1, 1, figsize=(12, 8))

    positions: dict[int, tuple[float, float]] = {}
    edges: list[tuple[int, int, int]] = []
    labels: dict[int, str] = {}
    colors: dict[int, float] = {}

    root_count = trie.root.count if trie.root.count > 0 else 1
    width = max(trie.num_variants * 2, 4)

    _layout_tree(trie.root, 0, 0, width, 0, positions, edges, labels, colors, root_count)

    max_lw = 12.0
    min_lw = 0.5
    for parent_id, child_id, count in edges:
        px, py = positions[parent_id]
        cx, cy = positions[child_id]
        pct = count / root_count * 100
        lw = min_lw + (max_lw - min_lw) * (count / root_count)
        ax.plot(
            [px, cx], [py, cy], color="steelblue", linewidth=lw, alpha=0.7, solid_capstyle="round"
        )
        mid_x, mid_y = (px + cx) / 2, (py + cy) / 2
        ax.annotate(
            f"{pct:.1f}%",
            (mid_x, mid_y),
            fontsize=6,
            ha="center",
            va="center",
            color="white",
            fontweight="bold",
            bbox={"boxstyle": "round,pad=0.15", "fc": "steelblue", "ec": "none", "alpha": 0.85},
            zorder=4,
        )

    for node_id, (x, y) in positions.items():
        intensity = colors.get(node_id, 0.0)
        color = plt.cm.Blues(0.3 + 0.7 * intensity)
        ax.scatter(x, y, s=200, c=[color], edgecolors="navy", linewidth=0.5, zorder=5)
        ax.annotate(
            labels[node_id],
            (x, y),
            textcoords="offset points",
            xytext=(0, 12),
            ha="center",
            fontsize=7,
            fontweight="bold",
        )

    ax.set_title("Variant Trie Dendrogram", fontsize=14, fontweight="bold")
    ax.axis("off")
    return ax


def save_variant_trie(trie: VariantTrie, path: str) -> None:
    """Save variant trie visualization to file."""
    fmt = infer_format(path)
    fig, ax = plt.subplots(1, 1, figsize=(12, 8))
    render_variant_trie(trie, ax=ax)
    fig.tight_layout()
    fig.savefig(path, format=fmt, dpi=150, bbox_inches="tight")
    plt.close(fig)


def render_variant_trie_svg(trie: VariantTrie) -> str:
    """Render variant trie to SVG string."""
    fig, ax = plt.subplots(1, 1, figsize=(12, 8))
    render_variant_trie(trie, ax=ax)
    fig.tight_layout()
    buf = io.StringIO()
    fig.savefig(buf, format="svg", bbox_inches="tight")
    plt.close(fig)
    return buf.getvalue()


def render_variant_trie_png(trie: VariantTrie) -> bytes:
    """Render variant trie to PNG bytes."""
    fig, ax = plt.subplots(1, 1, figsize=(12, 8))
    render_variant_trie(trie, ax=ax)
    fig.tight_layout()
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150, bbox_inches="tight")
    plt.close(fig)
    return buf.getvalue()
