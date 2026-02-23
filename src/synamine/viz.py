"""High-level visualization API."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from synamine.models.dfg import DirectlyFollowsGraph
from synamine.models.petri_net import PetriNet
from synamine.models.process_tree import ProcessTree
from synamine.models.variant_trie import VariantTrie

if TYPE_CHECKING:
    from matplotlib.figure import Figure

    from synamine.models.log import EventLog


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


def view_petri_net(net: PetriNet) -> None:
    """Display a Petri Net interactively."""
    import graphviz

    from synamine.visualization.petri_net import render_petri_net_dot

    dot_source = render_petri_net_dot(net)
    g = graphviz.Source(dot_source)
    g.view()


def view_process_tree(tree: ProcessTree) -> None:
    """Display a Process Tree interactively."""
    import graphviz

    from synamine.visualization.process_tree import render_process_tree_dot

    dot_source = render_process_tree_dot(tree)
    g = graphviz.Source(dot_source)
    g.view()


def save_visualization(
    model: VariantTrie | DirectlyFollowsGraph | PetriNet | ProcessTree,
    path: str,
    **kwargs: Any,
) -> None:
    """Save a model visualization to file.

    Parameters
    ----------
    model : VariantTrie | DirectlyFollowsGraph | PetriNet | ProcessTree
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
    elif isinstance(model, PetriNet):
        from synamine.visualization.petri_net import save_petri_net

        save_petri_net(model, path)
    elif isinstance(model, ProcessTree):
        from synamine.visualization.process_tree import save_process_tree

        save_process_tree(model, path)
    else:
        msg = f"Unsupported model type for visualization: {type(model).__name__}"
        raise TypeError(msg)


# ── Chart visualizations ─────────────────────────────────────────────────────


def plot_activity_frequencies(log: EventLog, *, path: str | None = None) -> Figure | None:
    """Plot activity frequency bar chart."""
    from synamine.visualization.charts import plot_activity_frequencies as _plot

    return _plot(log, path=path)


def plot_case_durations(log: EventLog, *, path: str | None = None) -> Figure | None:
    """Plot case duration histogram."""
    from synamine.visualization.charts import plot_case_durations as _plot

    return _plot(log, path=path)


def plot_case_lengths(log: EventLog, *, path: str | None = None) -> Figure | None:
    """Plot case length histogram."""
    from synamine.visualization.charts import plot_case_lengths as _plot

    return _plot(log, path=path)


def plot_start_end_activities(log: EventLog, *, path: str | None = None) -> Figure | None:
    """Plot start and end activity bar chart."""
    from synamine.visualization.charts import plot_start_end_activities as _plot

    return _plot(log, path=path)


def plot_variant_frequencies(
    log: EventLog, *, path: str | None = None, top_k: int = 10
) -> Figure | None:
    """Plot top-k variant frequency bar chart."""
    from synamine.visualization.charts import plot_variant_frequencies as _plot

    return _plot(log, path=path, top_k=top_k)


def plot_cases_over_time(
    log: EventLog, *, path: str | None = None, freq: str = "W"
) -> Figure | None:
    """Plot cases over time line chart."""
    from synamine.visualization.charts import plot_cases_over_time as _plot

    return _plot(log, path=path, freq=freq)
