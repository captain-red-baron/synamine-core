"""High-level visualization API."""

from __future__ import annotations

from synamine.models.dfg import DirectlyFollowsGraph
from synamine.models.variant_trie import VariantTrie


def view_variant_trie(trie: VariantTrie) -> None:
    """Display a variant trie dendrogram interactively."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    from synamine.visualization.variant_trie import render_variant_trie

    fig, ax = plt.subplots(1, 1, figsize=(12, 8))
    render_variant_trie(trie, ax=ax)
    fig.tight_layout()
    plt.show()


def view_dfg(dfg: DirectlyFollowsGraph) -> None:
    """Display a DFG interactively."""
    import graphviz

    from synamine.visualization.dfg import render_dfg_dot

    dot_source = render_dfg_dot(dfg)
    g = graphviz.Source(dot_source)
    g.view()


def save_visualization(model: VariantTrie | DirectlyFollowsGraph, path: str) -> None:
    """Save a model visualization to file.

    Parameters
    ----------
    model : VariantTrie | DirectlyFollowsGraph
        The model to visualize.
    path : str
        Output file path. Format is inferred from extension (.png, .svg, .pdf).
    """
    if isinstance(model, VariantTrie):
        from synamine.visualization.variant_trie import save_variant_trie

        save_variant_trie(model, path)
    elif isinstance(model, DirectlyFollowsGraph):
        from synamine.visualization.dfg import save_dfg

        save_dfg(model, path)
    else:
        msg = f"Unsupported model type for visualization: {type(model).__name__}"
        raise TypeError(msg)
