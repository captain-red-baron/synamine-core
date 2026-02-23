from pathlib import Path

import synamine

DATA_DIR = Path(__file__).parent / "data"


class TestEndToEnd:
    def test_csv_to_dfg(self):
        log = synamine.read_csv(DATA_DIR / "running_example.csv")
        assert log.num_cases > 0
        dfg = synamine.discover_dfg(log)
        assert len(dfg.edges) > 0
        assert len(dfg.start_activities) > 0

    def test_csv_to_variant_trie(self):
        log = synamine.read_csv(DATA_DIR / "running_example.csv")
        trie = synamine.discover_variant_trie(log)
        assert trie.num_variants > 0
        assert all(count > 0 for _, count in trie.variants())

    def test_filter_then_discover(self):
        log = synamine.read_csv(DATA_DIR / "running_example.csv")
        start_acts = synamine.get_start_activities(log)
        first_activity = next(iter(start_acts.keys()))
        filtered = synamine.filter_by_activity(log, activities=[first_activity])
        dfg = synamine.discover_dfg(filtered)
        assert len(dfg.edges) > 0

    def test_xes_to_dfg(self):
        log = synamine.read_xes(DATA_DIR / "running_example.xes")
        assert log.num_cases > 0
        dfg = synamine.discover_dfg(log)
        assert len(dfg.edges) > 0

    def test_xes_to_variant_trie(self):
        log = synamine.read_xes(DATA_DIR / "running_example.xes")
        trie = synamine.discover_variant_trie(log)
        assert trie.num_variants > 0

    def test_csv_xes_consistency(self):
        log_csv = synamine.read_csv(DATA_DIR / "running_example.csv")
        log_xes = synamine.read_xes(DATA_DIR / "running_example.xes")
        assert log_csv.num_cases == log_xes.num_cases
        assert set(log_csv.activities) == set(log_xes.activities)

    def test_stats_pipeline(self):
        log = synamine.read_csv(DATA_DIR / "running_example.csv")
        variants = synamine.get_variants(log)
        assert len(variants) > 0
        activities = synamine.get_activities(log)
        assert len(activities) > 0
        durations = synamine.get_case_durations(log)
        assert len(durations) == log.num_cases

    def test_filter_by_variant_then_stats(self):
        log = synamine.read_csv(DATA_DIR / "running_example.csv")
        filtered = synamine.filter_by_variant(log, top_k=2)
        assert filtered.num_cases <= log.num_cases
        variants = synamine.get_variants(filtered)
        assert len(variants) <= 2

    def test_temporal_filter_then_discover(self):
        from datetime import datetime

        log = synamine.read_csv(DATA_DIR / "running_example.csv")
        filtered = synamine.filter_by_timeframe(log, start=datetime(2024, 1, 1))
        assert filtered.num_cases > 0
        dfg = synamine.discover_dfg(filtered)
        assert len(dfg.edges) > 0

    def test_full_pipeline_csv(self):
        """Full pipeline: read -> stats -> filter -> discover -> visualize."""
        import tempfile

        log = synamine.read_csv(DATA_DIR / "running_example.csv")
        assert log.num_cases == 10

        variants = synamine.get_variants(log)
        assert len(variants) > 0

        filtered = synamine.filter_by_variant(log, top_k=3)
        dfg = synamine.discover_dfg(filtered)
        assert len(dfg.edges) > 0

        trie = synamine.discover_variant_trie(filtered)
        assert trie.num_variants > 0

        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
            synamine.save_visualization(dfg, f.name)
            assert Path(f.name).stat().st_size > 0

    def test_csv_to_petri_net_alpha(self):
        log = synamine.read_csv(DATA_DIR / "running_example.csv")
        net = synamine.discover_petri_net(log, algorithm="alpha")
        assert isinstance(net, synamine.PetriNet)
        assert len(net.transitions) > 0
        assert net.initial_marking is not None
        assert net.final_marking is not None

    def test_csv_to_petri_net_heuristic(self):
        log = synamine.read_csv(DATA_DIR / "running_example.csv")
        net = synamine.discover_petri_net(log, algorithm="heuristic")
        assert isinstance(net, synamine.PetriNet)
        assert len(net.transitions) > 0

    def test_csv_to_process_tree(self):
        log = synamine.read_csv(DATA_DIR / "running_example.csv")
        tree = synamine.discover_process_tree(log)
        assert isinstance(tree, synamine.ProcessTree)
        leaf_labels = {leaf.label for leaf in tree.leaves() if leaf.label}
        assert len(leaf_labels) > 0

    def test_xes_to_petri_net(self):
        log = synamine.read_xes(DATA_DIR / "running_example.xes")
        net = synamine.discover_petri_net(log, algorithm="alpha")
        assert isinstance(net, synamine.PetriNet)
        assert len(net.transitions) > 0

    def test_xes_to_process_tree(self):
        log = synamine.read_xes(DATA_DIR / "running_example.xes")
        tree = synamine.discover_process_tree(log)
        assert isinstance(tree, synamine.ProcessTree)
        leaf_labels = {leaf.label for leaf in tree.leaves() if leaf.label}
        assert len(leaf_labels) > 0

    def test_dfg_to_petri_net_conversion(self):
        log = synamine.read_csv(DATA_DIR / "running_example.csv")
        dfg = synamine.discover_dfg(log)
        net = synamine.convert_dfg_to_petri_net(dfg)
        assert isinstance(net, synamine.PetriNet)
        assert len(net.transitions) == len(dfg.activities)

    def test_filter_then_discover_petri_net(self):
        log = synamine.read_csv(DATA_DIR / "running_example.csv")
        start_acts = synamine.get_start_activities(log)
        first_activity = next(iter(start_acts.keys()))
        filtered = synamine.filter_by_activity(log, activities=[first_activity])
        net = synamine.discover_petri_net(filtered)
        assert len(net.transitions) > 0

    def test_filter_then_discover_process_tree(self):
        log = synamine.read_csv(DATA_DIR / "running_example.csv")
        filtered = synamine.filter_by_variant(log, top_k=3)
        tree = synamine.discover_process_tree(filtered)
        assert isinstance(tree, synamine.ProcessTree)

    def test_all_algorithms_same_activities(self):
        log = synamine.read_csv(DATA_DIR / "running_example.csv")
        net_alpha = synamine.discover_petri_net(log, algorithm="alpha")
        net_heuristic = synamine.discover_petri_net(log, algorithm="heuristic")
        tree = synamine.discover_process_tree(log)
        alpha_acts = {t.label for t in net_alpha.transitions if t.label}
        heuristic_acts = {t.label for t in net_heuristic.transitions if t.label}
        tree_acts = {leaf.label for leaf in tree.leaves() if leaf.label}
        assert alpha_acts == heuristic_acts
        assert alpha_acts == tree_acts

    def test_version_accessible(self):
        assert synamine.__version__ == "0.1.0"
