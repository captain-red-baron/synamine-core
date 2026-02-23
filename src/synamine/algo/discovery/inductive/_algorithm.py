"""Inductive Miner discovery algorithm -- recursive activity partitioning."""

from __future__ import annotations

from collections import defaultdict

from synamine.algo.discovery.inductive._config import InductiveConfig
from synamine.models.log import EventLog
from synamine.models.process_tree import Operator, ProcessTree


def apply(log: EventLog, config: InductiveConfig | None = None) -> ProcessTree:
    """Discover a Process Tree from an event log using the Inductive Miner.

    Parameters
    ----------
    log : EventLog
        The event log to analyze.
    config : InductiveConfig, optional
        Algorithm configuration.

    Returns
    -------
    ProcessTree
    """
    cfg = config or InductiveConfig()
    traces = _extract_traces(log)
    activities = _get_activities(traces)

    if cfg.noise_threshold > 0:
        traces = _filter_infrequent(traces, cfg.noise_threshold)

    return _im_recursive(traces, activities)


def _extract_traces(log: EventLog) -> list[tuple[str, ...]]:
    """Extract activity sequences from event log."""
    schema = log.schema
    df = log.df
    traces: list[tuple[str, ...]] = []
    for _, group in df.groupby(schema.case_id, sort=False):
        sorted_group = group.sort_values(schema.timestamp)
        traces.append(tuple(sorted_group[schema.activity].tolist()))
    return traces


def _get_activities(traces: list[tuple[str, ...]]) -> set[str]:
    """Get all unique activities from traces."""
    activities: set[str] = set()
    for trace in traces:
        activities.update(trace)
    return activities


def _filter_infrequent(
    traces: list[tuple[str, ...]],
    noise_threshold: float,
) -> list[tuple[str, ...]]:
    """Filter infrequent directly-follows edges from traces."""
    # Count DF frequencies
    df_freq: dict[tuple[str, str], int] = defaultdict(int)
    for trace in traces:
        for i in range(len(trace) - 1):
            df_freq[(trace[i], trace[i + 1])] += 1

    if not df_freq:
        return traces

    max_freq = max(df_freq.values())
    min_count = max_freq * noise_threshold

    # Filter: rebuild traces keeping only frequent transitions
    filtered_edges = {pair for pair, count in df_freq.items() if count >= min_count}

    result: list[tuple[str, ...]] = []
    for trace in traces:
        filtered: list[str] = []
        for i, act in enumerate(trace):
            if i == 0 or (trace[i - 1], act) in filtered_edges:
                filtered.append(act)
        if filtered:
            result.append(tuple(filtered))

    return result


def _im_recursive(traces: list[tuple[str, ...]], activities: set[str]) -> ProcessTree:
    """Core recursive function of the Inductive Miner."""
    # Base cases
    if not activities:
        return ProcessTree()  # tau

    if len(activities) == 1:
        return ProcessTree(label=next(iter(activities)))

    if not traces:
        return ProcessTree()  # tau

    # Build DFG
    dfg = _build_dfg(traces)
    start_activities = _get_start_activities(traces)
    end_activities = _get_end_activities(traces)

    # Try cuts in order
    # 1. XOR cut
    xor_groups = _try_xor_cut(activities, dfg)
    if xor_groups is not None:
        root = ProcessTree(operator=Operator.XOR)
        for group in xor_groups:
            projected = _project_traces(traces, group)
            child = _im_recursive(projected, group)
            root.add_child(child)
        return root

    # 2. Sequence cut
    seq_groups = _try_sequence_cut(activities, dfg)
    if seq_groups is not None:
        root = ProcessTree(operator=Operator.SEQUENCE)
        for group in seq_groups:
            projected = _project_traces(traces, group)
            child = _im_recursive(projected, group)
            root.add_child(child)
        return root

    # 3. Parallel cut
    par_groups = _try_parallel_cut(activities, dfg, start_activities, end_activities, traces)
    if par_groups is not None:
        root = ProcessTree(operator=Operator.PARALLEL)
        for group in par_groups:
            projected = _project_traces(traces, group)
            child = _im_recursive(projected, group)
            root.add_child(child)
        return root

    # 4. Loop cut
    loop_groups = _try_loop_cut(activities, dfg, start_activities, end_activities)
    if loop_groups is not None:
        root = ProcessTree(operator=Operator.LOOP)
        for group in loop_groups:
            projected = _project_traces(traces, group)
            child = _im_recursive(projected, group)
            root.add_child(child)
        return root

    # 5. Fall-through: flower model
    return _flower_model(activities)


def _build_dfg(traces: list[tuple[str, ...]]) -> dict[str, set[str]]:
    """Build adjacency-list DFG from trace list."""
    dfg: dict[str, set[str]] = defaultdict(set)
    for trace in traces:
        for i in range(len(trace) - 1):
            dfg[trace[i]].add(trace[i + 1])
    return dict(dfg)


def _get_start_activities(traces: list[tuple[str, ...]]) -> set[str]:
    """Get start activities from traces."""
    return {trace[0] for trace in traces if trace}


def _get_end_activities(traces: list[tuple[str, ...]]) -> set[str]:
    """Get end activities from traces."""
    return {trace[-1] for trace in traces if trace}


def _project_traces(
    traces: list[tuple[str, ...]],
    activities: set[str],
) -> list[tuple[str, ...]]:
    """Filter each trace to only contain activities in the given set."""
    result: list[tuple[str, ...]] = []
    for trace in traces:
        projected = tuple(a for a in trace if a in activities)
        if projected:
            result.append(projected)
    return result


def _connected_components_undirected(
    activities: set[str],
    dfg: dict[str, set[str]],
) -> list[set[str]]:
    """Find connected components in undirected version of DFG."""
    # Build undirected adjacency
    adj: dict[str, set[str]] = defaultdict(set)
    for a in activities:
        adj.setdefault(a, set())
    for src, targets in dfg.items():
        if src in activities:
            for tgt in targets:
                if tgt in activities:
                    adj[src].add(tgt)
                    adj[tgt].add(src)

    visited: set[str] = set()
    components: list[set[str]] = []

    for act in activities:
        if act in visited:
            continue
        # BFS
        component: set[str] = set()
        queue = [act]
        while queue:
            node = queue.pop()
            if node in visited:
                continue
            visited.add(node)
            component.add(node)
            for neighbor in adj.get(node, set()):
                if neighbor not in visited:
                    queue.append(neighbor)
        if component:
            components.append(component)

    return components


def _try_xor_cut(
    activities: set[str],
    dfg: dict[str, set[str]],
) -> list[set[str]] | None:
    """Try to find an XOR cut (connected components in undirected DFG)."""
    components = _connected_components_undirected(activities, dfg)
    if len(components) > 1:
        return components
    return None


def _tarjan_scc(
    activities: set[str],
    dfg: dict[str, set[str]],
) -> list[set[str]]:
    """Find strongly connected components using Tarjan's algorithm."""
    index_counter = [0]
    stack: list[str] = []
    lowlink: dict[str, int] = {}
    index: dict[str, int] = {}
    on_stack: set[str] = set()
    sccs: list[set[str]] = []

    def strongconnect(v: str) -> None:
        index[v] = index_counter[0]
        lowlink[v] = index_counter[0]
        index_counter[0] += 1
        stack.append(v)
        on_stack.add(v)

        for w in dfg.get(v, set()):
            if w not in activities:
                continue
            if w not in index:
                strongconnect(w)
                lowlink[v] = min(lowlink[v], lowlink[w])
            elif w in on_stack:
                lowlink[v] = min(lowlink[v], index[w])

        if lowlink[v] == index[v]:
            scc: set[str] = set()
            while True:
                w = stack.pop()
                on_stack.discard(w)
                scc.add(w)
                if w == v:
                    break
            sccs.append(scc)

    for v in activities:
        if v not in index:
            strongconnect(v)

    return sccs


def _try_sequence_cut(
    activities: set[str],
    dfg: dict[str, set[str]],
) -> list[set[str]] | None:
    """Try to find a sequence cut using SCCs and topological ordering."""
    sccs = _tarjan_scc(activities, dfg)
    if len(sccs) <= 1:
        return None

    # Build condensation graph (DAG of SCCs)
    scc_map: dict[str, int] = {}
    for i, scc in enumerate(sccs):
        for act in scc:
            scc_map[act] = i

    n = len(sccs)
    adj_scc: dict[int, set[int]] = defaultdict(set)

    for src, targets in dfg.items():
        if src not in activities:
            continue
        src_scc = scc_map[src]
        for tgt in targets:
            if tgt not in activities:
                continue
            tgt_scc = scc_map[tgt]
            if src_scc != tgt_scc:
                adj_scc[src_scc].add(tgt_scc)

    # Compute transitive reachability in condensation DAG
    reachable: dict[int, set[int]] = {i: set() for i in range(n)}
    # Topological sort first
    in_degree: dict[int, int] = {i: 0 for i in range(n)}
    for _src_idx, targets in adj_scc.items():
        for tgt_idx in targets:
            in_degree[tgt_idx] += 1

    queue = [i for i in range(n) if in_degree[i] == 0]
    topo_order: list[int] = []
    while queue:
        node = queue.pop(0)
        topo_order.append(node)
        for neighbor in adj_scc.get(node, set()):
            in_degree[neighbor] -= 1
            if in_degree[neighbor] == 0:
                queue.append(neighbor)

    if len(topo_order) != n:
        return None

    # Build reachability in reverse topological order
    for node in reversed(topo_order):
        for neighbor in adj_scc.get(node, set()):
            reachable[node].add(neighbor)
            reachable[node].update(reachable[neighbor])

    # Merge SCCs that have no path between them (same topological level)
    # Two SCCs i, j can be merged if neither i reaches j nor j reaches i
    # Use union-find to group them
    parent = list(range(n))

    def find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(x: int, y: int) -> None:
        px, py = find(x), find(y)
        if px != py:
            parent[px] = py

    # Merge SCCs with no ordering between them
    for i in range(n):
        for j in range(i + 1, n):
            if j not in reachable[i] and i not in reachable[j]:
                union(i, j)

    # Group merged SCCs
    groups_map: dict[int, set[str]] = defaultdict(set)
    for i in range(n):
        root = find(i)
        groups_map[root].update(sccs[i])

    merged_groups = list(groups_map.values())
    if len(merged_groups) <= 1:
        return None

    # Order merged groups by reachability
    # A group comes before another if any SCC in it reaches any SCC in the other
    group_list = list(merged_groups)
    group_scc_indices: list[set[int]] = []
    for group in group_list:
        indices: set[int] = set()
        for act in group:
            indices.add(scc_map[act])
        group_scc_indices.append(indices)

    # Sort groups: group A before group B if any SCC in A reaches any SCC in B
    def _group_reaches(ga_idx: int, gb_idx: int) -> bool:
        for si in group_scc_indices[ga_idx]:
            for sj in group_scc_indices[gb_idx]:
                if sj in reachable[si]:
                    return True
        return False

    # Simple insertion sort based on reachability
    order = list(range(len(group_list)))
    for i in range(1, len(order)):
        j = i
        while j > 0 and _group_reaches(order[j], order[j - 1]):
            order[j], order[j - 1] = order[j - 1], order[j]
            j -= 1

    return [group_list[i] for i in order]


def _try_parallel_cut(
    activities: set[str],
    dfg: dict[str, set[str]],
    start_activities: set[str],
    end_activities: set[str],
    traces: list[tuple[str, ...]] | None = None,
) -> list[set[str]] | None:
    """Try to find a parallel cut by removing bidirectional edges."""
    # Build directed-only graph (remove edges where both directions exist)
    directed_only: dict[str, set[str]] = defaultdict(set)
    for src, targets in dfg.items():
        if src not in activities:
            continue
        for tgt in targets:
            if tgt not in activities:
                continue
            # Keep edge only if it's NOT bidirectional
            if src not in dfg.get(tgt, set()):
                directed_only[src].add(tgt)

    # Check if removing bidirectional edges disconnects the graph
    components = _connected_components_undirected(activities, directed_only)
    if len(components) > 1:
        # Validate: each partition must contain at least one start activity
        # and one end activity (true parallel means any partition can go first/last)
        for comp in components:
            if not (comp & start_activities) or not (comp & end_activities):
                return None
        # Validate: in true parallel, every trace must contain activities from
        # every partition (all branches are always executed)
        if traces is not None:
            for trace in traces:
                trace_acts = set(trace) & activities
                for comp in components:
                    if not (trace_acts & comp):
                        return None
        return components
    return None


def _try_loop_cut(
    activities: set[str],
    dfg: dict[str, set[str]],
    start_activities: set[str],
    end_activities: set[str],
) -> list[set[str]] | None:
    """Try to find a loop cut."""
    # Body = activities connected to start activities
    # without going through non-start activities first
    body: set[str] = set()
    queue = list(start_activities & activities)
    visited: set[str] = set()

    # BFS from start activities, but only following edges to activities
    # that are reachable without leaving the "body" concept
    while queue:
        act = queue.pop(0)
        if act in visited:
            continue
        visited.add(act)
        body.add(act)
        for tgt in dfg.get(act, set()):
            if tgt not in activities or tgt in visited:
                continue
            # Check if tgt connects back to any start activity
            # (which would make it a redo activity)
            tgt_connects_to_start = False
            for s in start_activities & activities:
                if s in dfg.get(tgt, set()):
                    tgt_connects_to_start = True
                    break
            if not tgt_connects_to_start:
                queue.append(tgt)

    # If body is all activities, no loop cut
    if body == activities:
        return None

    # Redo = remaining activities
    redo = activities - body

    if not redo:
        return None

    # Find connected components in redo
    redo_dfg: dict[str, set[str]] = {}
    for src, targets in dfg.items():
        if src in redo:
            redo_dfg[src] = {t for t in targets if t in redo}

    redo_components = _connected_components_undirected(redo, redo_dfg)

    # Return [body, redo1, redo2, ...]
    return [body, *redo_components]


def _flower_model(activities: set[str]) -> ProcessTree:
    """Create a flower model (fallback when no cut is found)."""
    # LOOP(XOR(all activities), tau)
    loop = ProcessTree(operator=Operator.LOOP)

    xor = ProcessTree(operator=Operator.XOR)
    for act in sorted(activities):
        xor.add_child(ProcessTree(label=act))

    loop.add_child(xor)
    loop.add_child(ProcessTree())  # tau

    return loop
