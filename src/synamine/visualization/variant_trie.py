"""Variant trie dendrogram visualization using matplotlib."""

from __future__ import annotations

import io
from typing import TYPE_CHECKING, Literal

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from matplotlib.text import Text

from synamine.visualization._common import infer_format

if TYPE_CHECKING:
    from matplotlib.axes import Axes
    from matplotlib.figure import Figure

    from synamine.models.variant_trie import VariantTrie, VariantTrieNode

# ---------------------------------------------------------------------------
# Strategy type
# ---------------------------------------------------------------------------

LabelStrategy = Literal["auto", "truncate", "hide"]
_DEFAULT_LABEL_STRATEGY: LabelStrategy = "auto"
_VALID_STRATEGIES: frozenset[str] = frozenset({"auto", "truncate", "hide"})

PctReference = Literal["absolute", "relative"]
_VALID_PCT_REFERENCES: frozenset[str] = frozenset({"absolute", "relative"})

# Minimum horizontal data-units per leaf node.
_MIN_LEAF_GAP = 1.5

# Box padding (fraction of text size added on each side).
_BOX_PAD_X = 0.15
_BOX_PAD_Y = 0.2

# Frequency threshold below which "hide" strategy abbreviates labels.
_HIDE_THRESHOLD = 0.05


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _count_leaves(node: VariantTrieNode) -> int:
    """Count leaf descendants (or 1 if the node is itself a leaf)."""
    if not node.children:
        return 1
    return sum(_count_leaves(c) for c in node.children.values())


def _measure_text_size(
    text: str,
    fontsize: float,
    fig: Figure,
) -> tuple[float, float]:
    """Return (width, height) of *text* in inches."""
    renderer = fig.canvas.get_renderer()
    tmp = Text(0, 0, text, fontsize=fontsize, fontweight="bold")
    tmp.set_figure(fig)
    bbox = tmp.get_window_extent(renderer)
    dpi = fig.dpi
    return bbox.width / dpi, bbox.height / dpi


def _text_color_for_bg(rgba: tuple[float, ...]) -> str:
    """Return ``"white"`` or ``"black"`` for best contrast against *rgba*.

    Uses the W3C relative luminance formula (sRGB weighted).
    """
    r, g, b = rgba[0], rgba[1], rgba[2]
    luminance = 0.2126 * r + 0.7152 * g + 0.0722 * b
    return "white" if luminance < 0.5 else "black"


# ---------------------------------------------------------------------------
# Layout
# ---------------------------------------------------------------------------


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
    node_counts: dict,
    y_step: float = 1.0,
) -> None:
    """Compute positions for tree layout recursively.

    Width is allocated proportional to the number of leaf descendants
    rather than trace count, so every leaf gets roughly equal horizontal
    space regardless of how many traces flow through it.
    """
    positions[id(node)] = (x, y)

    if node.is_root:
        labels[id(node)] = f"ROOT ({node.count})"
    else:
        labels[id(node)] = f"{node.activity} ({node.count})"

    intensity = node.count / root_count if root_count > 0 else 0.0
    colors[id(node)] = intensity
    node_counts[id(node)] = node.count

    children = list(node.children.values())
    if not children:
        return

    child_leaf_counts = [_count_leaves(c) for c in children]
    total_leaves = sum(child_leaf_counts)

    current_x = x - width / 2
    for child, leaf_count in zip(children, child_leaf_counts, strict=True):
        child_width = width * (leaf_count / total_leaves)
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
            node_counts,
            y_step,
        )
        current_x += child_width


# ---------------------------------------------------------------------------
# Box sizing
# ---------------------------------------------------------------------------


def _compute_box_sizes(
    labels: dict[int, str],
    node_fs: float,
    fig: Figure,
    data_per_inch_x: float,
    data_per_inch_y: float,
    label_strategy: LabelStrategy,
    root_count: int,
    node_counts: dict[int, int],
    max_box_data_width: float | None = None,
) -> dict[int, tuple[float, float, str]]:
    """Return ``{node_id: (box_width, box_height, display_label)}`` in data coords.

    ``label_strategy`` controls how labels are adjusted:
    * ``"auto"``     --full label, box sized to fit.
    * ``"truncate"`` --label trimmed with ``…`` to stay within *max_box_data_width*.
    * ``"hide"``     --low-frequency nodes show count only.
    """
    result: dict[int, tuple[float, float, str]] = {}

    for nid, raw_label in labels.items():
        display = raw_label

        # Apply strategy
        if label_strategy == "hide":
            count = node_counts.get(nid, 0)
            if root_count > 0 and count / root_count < _HIDE_THRESHOLD:
                display = f"({count})"

        if label_strategy == "truncate" and max_box_data_width is not None:
            # Iteratively shorten until it fits
            max_text_w_inches = max_box_data_width / data_per_inch_x * (1 / (1 + 2 * _BOX_PAD_X))
            tw, th = _measure_text_size(display, node_fs, fig)
            if tw > max_text_w_inches and len(display) > 4:
                while tw > max_text_w_inches and len(display) > 4:
                    display = display[: len(display) - 2] + "\u2026"
                    tw, th = _measure_text_size(display, node_fs, fig)

        tw, th = _measure_text_size(display, node_fs, fig)
        box_w = tw * data_per_inch_x * (1 + 2 * _BOX_PAD_X)
        box_h = th * data_per_inch_y * (1 + 2 * _BOX_PAD_Y)

        result[nid] = (box_w, box_h, display)

    return result


# ---------------------------------------------------------------------------
# Figure sizing
# ---------------------------------------------------------------------------


def _compute_figsize(
    trie: VariantTrie,
    label_strategy: LabelStrategy = "auto",
) -> tuple[float, float]:
    """Compute figure dimensions based on tree size and label strategy."""
    num_leaves = max(trie.num_variants, 1)
    depth = max(trie.max_depth, 1)

    leaf_scale = {"auto": 1.2, "truncate": 1.1, "hide": 1.0}[label_strategy]
    width = max(num_leaves * leaf_scale, 8.0)
    width = min(width, 80.0)

    height = max(depth * 1.0 + 1.5, 5.0)
    height = min(height, 50.0)

    return (width, height)


def _adaptive_font_sizes(num_leaves: int) -> tuple[float, float]:
    """Return (node_fontsize, edge_fontsize) scaled to tree density."""
    if num_leaves <= 10:
        return 8.0, 7.0
    if num_leaves <= 30:
        return 7.0, 6.0
    if num_leaves <= 60:
        return 6.0, 5.0
    return 5.0, 4.0


# ---------------------------------------------------------------------------
# Core render
# ---------------------------------------------------------------------------


def render_variant_trie(
    trie: VariantTrie,
    ax: Axes | None = None,
    label_strategy: LabelStrategy = "auto",
    pct_reference: PctReference = "absolute",
) -> Axes:
    """Render a variant trie as a dendrogram on a matplotlib Axes.

    Parameters
    ----------
    trie : VariantTrie
        The trie to visualize.
    ax : Axes | None
        Optional matplotlib axes. Created automatically if *None*.
    label_strategy : ``"auto"`` | ``"truncate"`` | ``"hide"``
        How to handle label collisions:

        * ``"auto"`` (default) --boxes sized to fit the full label.
        * ``"truncate"`` --long labels are trimmed with an ellipsis.
        * ``"hide"`` --low-frequency nodes show count only.
    pct_reference : ``"absolute"`` | ``"relative"``
        What the edge percentages are relative to:

        * ``"absolute"`` (default) --percentage of all traces (root count).
        * ``"relative"`` --percentage of the parent node's count (branching probability).
    """
    if label_strategy not in _VALID_STRATEGIES:
        msg = (
            f"Invalid label_strategy {label_strategy!r}. "
            f"Must be one of: {', '.join(sorted(_VALID_STRATEGIES))}"
        )
        raise ValueError(msg)
    if pct_reference not in _VALID_PCT_REFERENCES:
        msg = (
            f"Invalid pct_reference {pct_reference!r}. "
            f"Must be one of: {', '.join(sorted(_VALID_PCT_REFERENCES))}"
        )
        raise ValueError(msg)

    figsize = _compute_figsize(trie, label_strategy)

    if ax is None:
        fig, ax = plt.subplots(1, 1, figsize=figsize)
    else:
        fig = ax.get_figure()

    # -- First-pass layout ---------------------------------------------------
    positions: dict[int, tuple[float, float]] = {}
    edges: list[tuple[int, int, int]] = []
    labels: dict[int, str] = {}
    colors: dict[int, float] = {}
    node_counts: dict[int, int] = {}

    root_count = trie.root.count if trie.root.count > 0 else 1
    num_leaves = max(trie.num_variants, 1)
    width = num_leaves * _MIN_LEAF_GAP

    _layout_tree(
        trie.root,
        0,
        0,
        width,
        0,
        positions,
        edges,
        labels,
        colors,
        root_count,
        node_counts,
    )

    node_fs, edge_fs = _adaptive_font_sizes(num_leaves)

    # -- Compute box sizes ---------------------------------------------------
    fig_w, fig_h = figsize
    data_per_inch_x = (width if width > 0 else 1.0) / fig_w
    data_per_inch_y = max(trie.max_depth, 1) / fig_h

    max_box_data_width = _MIN_LEAF_GAP * 0.9 if label_strategy == "truncate" else None

    box_sizes = _compute_box_sizes(
        labels,
        node_fs,
        fig,
        data_per_inch_x,
        data_per_inch_y,
        label_strategy,
        root_count,
        node_counts,
        max_box_data_width,
    )

    # -- Second pass: widen layout if boxes exceed gap -----------------------
    max_bw = max(bw for bw, _, _ in box_sizes.values()) if box_sizes else 0
    effective_gap = max(max_bw * 1.05, _MIN_LEAF_GAP)

    if effective_gap > _MIN_LEAF_GAP:
        positions.clear()
        edges.clear()
        labels.clear()
        colors.clear()
        node_counts.clear()
        width = num_leaves * effective_gap

        _layout_tree(
            trie.root,
            0,
            0,
            width,
            0,
            positions,
            edges,
            labels,
            colors,
            root_count,
            node_counts,
        )

        # Recompute box sizes with updated data scale
        data_per_inch_x = width / fig_w
        box_sizes = _compute_box_sizes(
            labels,
            node_fs,
            fig,
            data_per_inch_x,
            data_per_inch_y,
            label_strategy,
            root_count,
            node_counts,
            max_box_data_width,
        )

    # -- y_step: ensure vertical space for boxes -----------------------------
    max_bh = max(bh for _, bh, _ in box_sizes.values()) if box_sizes else 0
    y_step_used = max(1.0, max_bh * 1.5)

    # Re-run layout if y_step changed from default
    if y_step_used > 1.0:
        positions.clear()
        edges.clear()
        labels.clear()
        colors.clear()
        node_counts.clear()
        _layout_tree(
            trie.root,
            0,
            0,
            width,
            0,
            positions,
            edges,
            labels,
            colors,
            root_count,
            node_counts,
            y_step=y_step_used,
        )
        # Box sizes stay the same (only positions changed)

    # -- Draw edges ----------------------------------------------------------
    max_lw = 12.0
    min_lw = 0.5
    for parent_id, child_id, count in edges:
        px, py = positions[parent_id]
        cx, cy = positions[child_id]
        _, p_h, _ = box_sizes[parent_id]
        _, c_h, _ = box_sizes[child_id]
        if pct_reference == "relative":
            parent_count = node_counts.get(parent_id, root_count)
            pct = count / parent_count * 100 if parent_count > 0 else 0.0
        else:
            pct = count / root_count * 100
        lw = min_lw + (max_lw - min_lw) * (count / root_count)

        # Connect bottom of parent box to top of child box
        start_y = py - p_h / 2
        end_y = cy + c_h / 2

        ax.plot(
            [px, cx],
            [start_y, end_y],
            color="steelblue",
            linewidth=lw,
            alpha=0.7,
            solid_capstyle="round",
        )
        mid_x = (px + cx) / 2
        mid_y = (start_y + end_y) / 2
        ax.annotate(
            f"{pct:.1f}%",
            (mid_x, mid_y),
            fontsize=edge_fs,
            ha="center",
            va="center",
            color="white",
            fontweight="bold",
            bbox={"boxstyle": "round,pad=0.15", "fc": "steelblue", "ec": "none", "alpha": 0.85},
            zorder=4,
        )

    # -- Draw box nodes ------------------------------------------------------
    for node_id, (x, y) in positions.items():
        box_w, box_h, display_label = box_sizes[node_id]
        intensity = colors.get(node_id, 0.0)
        facecolor = plt.cm.Blues(0.3 + 0.7 * intensity)
        text_color = _text_color_for_bg(facecolor)

        rect = FancyBboxPatch(
            (x - box_w / 2, y - box_h / 2),
            box_w,
            box_h,
            boxstyle="round,pad=0.02",
            facecolor=facecolor,
            edgecolor="navy",
            linewidth=0.5,
            zorder=5,
        )
        ax.add_patch(rect)

        ax.text(
            x,
            y,
            display_label,
            ha="center",
            va="center",
            fontsize=node_fs,
            fontweight="bold",
            color=text_color,
            zorder=6,
            clip_on=True,
        )

    ax.set_title("Variant Trie Dendrogram", fontsize=14, fontweight="bold")
    ax.set_aspect("auto")
    ax.autoscale_view()
    ax.axis("off")
    return ax


# ---------------------------------------------------------------------------
# Output helpers
# ---------------------------------------------------------------------------


def save_variant_trie(
    trie: VariantTrie,
    path: str,
    label_strategy: LabelStrategy = "auto",
    pct_reference: PctReference = "absolute",
) -> None:
    """Save variant trie visualization to file."""
    fmt = infer_format(path)
    figsize = _compute_figsize(trie, label_strategy)
    fig, ax = plt.subplots(1, 1, figsize=figsize)
    render_variant_trie(trie, ax=ax, label_strategy=label_strategy, pct_reference=pct_reference)
    fig.tight_layout()
    fig.savefig(path, format=fmt, dpi=150, bbox_inches="tight")
    plt.close(fig)


def render_variant_trie_svg(
    trie: VariantTrie,
    label_strategy: LabelStrategy = "auto",
    pct_reference: PctReference = "absolute",
) -> str:
    """Render variant trie to SVG string."""
    figsize = _compute_figsize(trie, label_strategy)
    fig, ax = plt.subplots(1, 1, figsize=figsize)
    render_variant_trie(trie, ax=ax, label_strategy=label_strategy, pct_reference=pct_reference)
    fig.tight_layout()
    buf = io.StringIO()
    fig.savefig(buf, format="svg", bbox_inches="tight")
    plt.close(fig)
    return buf.getvalue()


def render_variant_trie_png(
    trie: VariantTrie,
    label_strategy: LabelStrategy = "auto",
    pct_reference: PctReference = "absolute",
) -> bytes:
    """Render variant trie to PNG bytes."""
    figsize = _compute_figsize(trie, label_strategy)
    fig, ax = plt.subplots(1, 1, figsize=figsize)
    render_variant_trie(trie, ax=ax, label_strategy=label_strategy, pct_reference=pct_reference)
    fig.tight_layout()
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150, bbox_inches="tight")
    plt.close(fig)
    return buf.getvalue()
