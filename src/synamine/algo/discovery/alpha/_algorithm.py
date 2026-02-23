"""Alpha Miner discovery algorithm -- footprint-based Petri Net discovery."""

from __future__ import annotations

from synamine.algo.discovery.alpha._config import AlphaConfig
from synamine.models.log import EventLog
from synamine.models.petri_net import Marking, PetriNet


def apply(log: EventLog, config: AlphaConfig | None = None) -> PetriNet:
    """Discover a Petri Net from an event log using the Alpha Miner.

    Parameters
    ----------
    log : EventLog
        The event log to analyze.
    config : AlphaConfig, optional
        Algorithm configuration.

    Returns
    -------
    PetriNet
    """
    cfg = config or AlphaConfig()

    # Step 1: Extract traces
    traces = _extract_traces(log)

    # Step 2: Compute directly-follows relation
    df_relation = _compute_df_relation(traces)

    # Step 2.5: Apply noise filtering if configured
    if cfg.noise_threshold > 0:
        df_relation = _filter_noise(traces, df_relation, cfg.noise_threshold)

    # Step 3: Derive ordering relations
    all_activities = _get_all_activities(traces)
    causality, _parallel, unrelated = _derive_relations(all_activities, df_relation)

    # Step 4: Find maximal pairs
    maximal_pairs = _find_maximal_pairs(causality, unrelated)

    # Step 5: Build Petri Net
    start_activities = _get_start_activities(traces)
    end_activities = _get_end_activities(traces)

    # Filter activities to only those reachable via causality when noise filtering
    if cfg.noise_threshold > 0:
        reachable: set[str] = set()
        for a, b in causality:
            reachable.add(a)
            reachable.add(b)
        reachable |= start_activities | end_activities
        all_activities = reachable & all_activities

    return _build_petri_net(all_activities, start_activities, end_activities, maximal_pairs)


def _extract_traces(log: EventLog) -> list[tuple[str, ...]]:
    """Extract activity sequences from event log."""
    schema = log.schema
    df = log.df
    traces: list[tuple[str, ...]] = []
    for _, group in df.groupby(schema.case_id, sort=False):
        sorted_group = group.sort_values(schema.timestamp)
        traces.append(tuple(sorted_group[schema.activity].tolist()))
    return traces


def _get_all_activities(traces: list[tuple[str, ...]]) -> set[str]:
    """Get all unique activities from traces."""
    activities: set[str] = set()
    for trace in traces:
        activities.update(trace)
    return activities


def _get_start_activities(traces: list[tuple[str, ...]]) -> set[str]:
    """Get all activities that start a trace."""
    return {trace[0] for trace in traces if trace}


def _get_end_activities(traces: list[tuple[str, ...]]) -> set[str]:
    """Get all activities that end a trace."""
    return {trace[-1] for trace in traces if trace}


def _compute_df_relation(traces: list[tuple[str, ...]]) -> set[tuple[str, str]]:
    """Compute the directly-follows relation from traces."""
    df_relation: set[tuple[str, str]] = set()
    for trace in traces:
        for i in range(len(trace) - 1):
            df_relation.add((trace[i], trace[i + 1]))
    return df_relation


def _filter_noise(
    traces: list[tuple[str, ...]],
    df_relation: set[tuple[str, str]],
    noise_threshold: float,
) -> set[tuple[str, str]]:
    """Filter infrequent directly-follows pairs based on noise threshold."""
    freq: dict[tuple[str, str], int] = {}
    for trace in traces:
        for i in range(len(trace) - 1):
            pair = (trace[i], trace[i + 1])
            freq[pair] = freq.get(pair, 0) + 1

    if not freq:
        return df_relation

    max_freq = max(freq.values())
    min_count = int(max_freq * noise_threshold)

    return {pair for pair in df_relation if freq.get(pair, 0) >= min_count}


def _derive_relations(
    activities: set[str],
    df_relation: set[tuple[str, str]],
) -> tuple[set[tuple[str, str]], set[tuple[str, str]], set[tuple[str, str]]]:
    """Derive causality, parallel, and unrelated relations."""
    causality: set[tuple[str, str]] = set()
    parallel: set[tuple[str, str]] = set()
    unrelated: set[tuple[str, str]] = set()

    for a in activities:
        for b in activities:
            ab = (a, b) in df_relation
            ba = (b, a) in df_relation
            if ab and not ba:
                causality.add((a, b))
            elif ab and ba:
                parallel.add((a, b))
            elif not ab and not ba:
                unrelated.add((a, b))

    return causality, parallel, unrelated


def _find_maximal_pairs(
    causality: set[tuple[str, str]],
    unrelated: set[tuple[str, str]],
) -> list[tuple[frozenset[str], frozenset[str]]]:
    """Find maximal pairs (A, B) for the Alpha Miner."""
    # Start with single-activity pairs from causality
    candidates: list[tuple[frozenset[str], frozenset[str]]] = []
    for a, b in causality:
        candidates.append((frozenset({a}), frozenset({b})))

    # Try expanding candidates
    expanded = True
    while expanded:
        expanded = False
        new_candidates: list[tuple[frozenset[str], frozenset[str]]] = []
        for set_a, set_b in candidates:
            # Try adding to set A
            for a2, _ in causality:
                if a2 in set_a:
                    continue
                if all((a2, a1) in unrelated and (a1, a2) in unrelated for a1 in set_a) and all(
                    (a2, b) in causality for b in set_b
                ):
                    new_pair = (set_a | {a2}, set_b)
                    if new_pair not in new_candidates and new_pair not in candidates:
                        new_candidates.append(new_pair)
                        expanded = True

            # Try adding to set B
            for _, b2 in causality:
                if b2 in set_b:
                    continue
                if all((b2, b1) in unrelated and (b1, b2) in unrelated for b1 in set_b) and all(
                    (a, b2) in causality for a in set_a
                ):
                    new_pair = (set_a, set_b | {b2})
                    if new_pair not in new_candidates and new_pair not in candidates:
                        new_candidates.append(new_pair)
                        expanded = True

        candidates.extend(new_candidates)

    # Filter to maximal: remove any (A, B) that is a subset of another (A', B')
    maximal: list[tuple[frozenset[str], frozenset[str]]] = []
    for i, (a_i, b_i) in enumerate(candidates):
        is_subset = False
        for j, (a_j, b_j) in enumerate(candidates):
            if i != j and a_i <= a_j and b_i <= b_j and (a_i < a_j or b_i < b_j):
                is_subset = True
                break
        if not is_subset and (a_i, b_i) not in maximal:
            maximal.append((a_i, b_i))

    return maximal


def _build_petri_net(
    activities: set[str],
    start_activities: set[str],
    end_activities: set[str],
    maximal_pairs: list[tuple[frozenset[str], frozenset[str]]],
) -> PetriNet:
    """Build Petri Net from Alpha Miner results."""
    net = PetriNet(name="alpha_miner")

    # One transition per activity
    transitions = {}
    for activity in sorted(activities):
        t = net.add_transition(name=activity, label=activity)
        transitions[activity] = t

    # One place per maximal pair
    for set_a, set_b in maximal_pairs:
        a_str = ",".join(sorted(set_a))
        b_str = ",".join(sorted(set_b))
        p = net.add_place(f"p_{{{a_str}}},{{{b_str}}}")
        for a in set_a:
            if a in transitions:
                net.add_arc(transitions[a], p)
        for b in set_b:
            if b in transitions:
                net.add_arc(p, transitions[b])

    # Source place
    source = net.add_place("p_source")
    for activity in start_activities:
        if activity in transitions:
            net.add_arc(source, transitions[activity])

    # Sink place
    sink = net.add_place("p_sink")
    for activity in end_activities:
        if activity in transitions:
            net.add_arc(transitions[activity], sink)

    # Markings
    net.initial_marking = Marking(tokens={source: 1})
    net.final_marking = Marking(tokens={sink: 1})

    return net
