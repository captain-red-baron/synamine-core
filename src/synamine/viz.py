"""High-level visualization API."""

from __future__ import annotations

from typing import Any

from synamine.models.dfg import DirectlyFollowsGraph
from synamine.models.variant_trie import VariantTrie


def view_variant_trie(
    trie: VariantTrie,
    label_strategy: str = "auto",
    pct_reference: str = "absolute",
) -> None:
    """Display a variant trie dendrogram interactively.

    Parameters
    ----------
    trie : VariantTrie
        The trie to visualize.
    label_strategy : str
        How to handle label collisions: ``"auto"``, ``"truncate"``, or ``"hide"``.
    pct_reference : str
        What edge percentages are relative to: ``"absolute"`` (root) or
        ``"relative"`` (parent node).
    """
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    from synamine.visualization.variant_trie import _compute_figsize, render_variant_trie

    figsize = _compute_figsize(trie, label_strategy)  # type: ignore[arg-type]
    fig, ax = plt.subplots(1, 1, figsize=figsize)
    render_variant_trie(trie, ax=ax, label_strategy=label_strategy, pct_reference=pct_reference)  # type: ignore[arg-type]
    fig.tight_layout()
    plt.show()


def view_dfg(dfg: DirectlyFollowsGraph) -> None:
    """Display a DFG interactively."""
    import graphviz

    from synamine.visualization.dfg import render_dfg_dot

    dot_source = render_dfg_dot(dfg)
    g = graphviz.Source(dot_source)
    g.view()


def save_visualization(
    model: VariantTrie | DirectlyFollowsGraph,
    path: str,
    **kwargs: Any,
) -> None:
    """Save a model visualization to file.

    Parameters
    ----------
    model : VariantTrie | DirectlyFollowsGraph
        The model to visualize.
    path : str
        Output file path. Format is inferred from extension (.png, .svg, .pdf).
    **kwargs
        Additional options forwarded to the renderer. For ``VariantTrie``:
        ``label_strategy`` controls label collision handling
        (``"auto"``, ``"truncate"``, ``"hide"``).
    """
    if isinstance(model, VariantTrie):
        from synamine.visualization.variant_trie import save_variant_trie

        save_variant_trie(model, path, **kwargs)
    elif isinstance(model, DirectlyFollowsGraph):
        from synamine.visualization.dfg import save_dfg

        save_dfg(model, path)
    else:
        msg = f"Unsupported model type for visualization: {type(model).__name__}"
        raise TypeError(msg)
