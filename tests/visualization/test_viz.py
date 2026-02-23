import itertools
import tempfile
from collections import defaultdict
from pathlib import Path

import pandas as pd
from matplotlib.patches import FancyBboxPatch

import synamine
from synamine.models.log import EventLog, EventLogSchema


def _make_log() -> EventLog:
    df = pd.DataFrame(
        {
            "case_id": ["1", "1", "1", "2", "2", "2", "3", "3", "3"],
            "activity": ["A", "B", "C", "A", "B", "C", "A", "B", "D"],
            "timestamp": pd.to_datetime(
                [
                    "2024-01-01 10:00",
                    "2024-01-01 11:00",
                    "2024-01-01 12:00",
                    "2024-01-02 10:00",
                    "2024-01-02 11:00",
                    "2024-01-02 12:00",
                    "2024-01-03 10:00",
                    "2024-01-03 11:00",
                    "2024-01-03 12:00",
                ]
            ),
        }
    )
    return EventLog(df, EventLogSchema())


def _make_dense_log() -> EventLog:
    """Create a log with many variants to stress-test the layout."""
    activities = ["A", "B", "C", "D", "E", "F", "G", "H"]
    rows = []
    case_id = 1
    base_ts = pd.Timestamp("2024-01-01")
    for combo in itertools.combinations(activities, 3):
        for event_idx, act in enumerate(combo):
            rows.append(
                {
                    "case_id": str(case_id),
                    "activity": act,
                    "timestamp": base_ts + pd.Timedelta(hours=event_idx),
                }
            )
        case_id += 1
    return EventLog(pd.DataFrame(rows), EventLogSchema())


def _make_imbalanced_log() -> EventLog:
    """Create a log where one variant is far more common than others."""
    rows = []
    case_id = 1
    base_ts = pd.Timestamp("2024-01-01")
    # 100 cases of A -> B -> C (dominant)
    for _ in range(100):
        for i, act in enumerate(["A", "B", "C"]):
            rows.append(
                {
                    "case_id": str(case_id),
                    "activity": act,
                    "timestamp": base_ts + pd.Timedelta(hours=i),
                }
            )
        case_id += 1
    # 1 case each of A -> B -> D, A -> B -> E, A -> X -> Y
    for suffix in [["A", "B", "D"], ["A", "B", "E"], ["A", "X", "Y"]]:
        for i, act in enumerate(suffix):
            rows.append(
                {
                    "case_id": str(case_id),
                    "activity": act,
                    "timestamp": base_ts + pd.Timedelta(hours=i),
                }
            )
        case_id += 1
    return EventLog(pd.DataFrame(rows), EventLogSchema())


class TestVariantTrieViz:
    def test_save_png(self):
        trie = synamine.discover_variant_trie(_make_log())
        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
            synamine.save_visualization(trie, f.name)
            assert Path(f.name).stat().st_size > 0

    def test_save_svg(self):
        trie = synamine.discover_variant_trie(_make_log())
        with tempfile.NamedTemporaryFile(suffix=".svg", delete=False) as f:
            synamine.save_visualization(trie, f.name)
            assert "<svg" in Path(f.name).read_text()

    def test_render_png_bytes(self):
        from synamine.visualization.variant_trie import render_variant_trie_png

        trie = synamine.discover_variant_trie(_make_log())
        data = render_variant_trie_png(trie)
        assert isinstance(data, bytes)
        assert len(data) > 0

    def test_render_svg_string(self):
        from synamine.visualization.variant_trie import render_variant_trie_svg

        trie = synamine.discover_variant_trie(_make_log())
        svg = render_variant_trie_svg(trie)
        assert "<svg" in svg


class TestDfgViz:
    def test_save_png(self):
        dfg = synamine.discover_dfg(_make_log())
        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
            synamine.save_visualization(dfg, f.name)
            assert Path(f.name).stat().st_size > 0

    def test_save_svg(self):
        dfg = synamine.discover_dfg(_make_log())
        with tempfile.NamedTemporaryFile(suffix=".svg", delete=False) as f:
            synamine.save_visualization(dfg, f.name)
            content = Path(f.name).read_text()
            assert "<svg" in content or "<?xml" in content

    def test_dot_source(self):
        from synamine.visualization.dfg import render_dfg_dot

        dfg = synamine.discover_dfg(_make_log())
        dot = render_dfg_dot(dfg)
        assert "digraph DFG" in dot
        assert '"A" -> "B"' in dot

    def test_render_png_bytes(self):
        from synamine.visualization.dfg import render_dfg_png

        dfg = synamine.discover_dfg(_make_log())
        data = render_dfg_png(dfg)
        assert isinstance(data, bytes)
        assert len(data) > 0


class TestSaveVisualizationErrors:
    def test_unsupported_model_type(self):
        import pytest

        with pytest.raises(TypeError, match="Unsupported model type"):
            synamine.save_visualization("not a model", "out.png")


class TestVariantTrieLayout:
    """Tests for collision-free dendrogram layout."""

    def _get_positions(self, log: EventLog) -> dict[int, tuple[float, float]]:
        from synamine.visualization.variant_trie import _MIN_LEAF_GAP, _layout_tree

        trie = synamine.discover_variant_trie(log)
        positions: dict[int, tuple[float, float]] = {}
        edges: list = []
        labels: dict = {}
        colors: dict = {}
        node_counts: dict = {}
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
        return positions

    def test_no_overlapping_nodes_at_same_depth(self):
        """Nodes at the same depth must have distinct x-positions."""
        positions = self._get_positions(_make_dense_log())
        by_depth: dict[float, list[float]] = defaultdict(list)
        for x, y in positions.values():
            by_depth[y].append(x)
        for y, xs in by_depth.items():
            xs.sort()
            for i in range(1, len(xs)):
                gap = xs[i] - xs[i - 1]
                assert gap > 0, f"Overlapping nodes at y={y}: gap={gap}"

    def test_imbalanced_tree_no_overlap(self):
        """Even with highly imbalanced counts, nodes must not overlap."""
        positions = self._get_positions(_make_imbalanced_log())
        by_depth: dict[float, list[float]] = defaultdict(list)
        for x, y in positions.values():
            by_depth[y].append(x)
        for y, xs in by_depth.items():
            xs.sort()
            for i in range(1, len(xs)):
                gap = xs[i] - xs[i - 1]
                assert gap > 0, f"Overlapping nodes at y={y}: gap={gap}"

    def test_leaf_minimum_spacing(self):
        """Leaf nodes must be separated by at least _MIN_LEAF_GAP."""
        from synamine.visualization.variant_trie import _MIN_LEAF_GAP

        positions = self._get_positions(_make_dense_log())
        # Leaves are at the deepest y for each branch — collect the bottom row
        min_y = min(y for _, y in positions.values())
        leaf_xs = sorted(x for x, y in positions.values() if y == min_y)
        for i in range(1, len(leaf_xs)):
            gap = leaf_xs[i] - leaf_xs[i - 1]
            assert gap >= _MIN_LEAF_GAP - 1e-9, f"Leaf spacing {gap:.3f} < {_MIN_LEAF_GAP}"

    def test_count_leaves(self):
        from synamine.visualization.variant_trie import _count_leaves

        trie = synamine.discover_variant_trie(_make_log())
        # _make_log has 3 cases: A->B->C (x2), A->B->D (x1) = 2 leaves
        assert _count_leaves(trie.root) == 2

    def test_count_leaves_dense(self):
        from synamine.visualization.variant_trie import _count_leaves

        trie = synamine.discover_variant_trie(_make_dense_log())
        assert _count_leaves(trie.root) == trie.num_variants

    def test_compute_figsize_scales_with_variants(self):
        from synamine.visualization.variant_trie import _compute_figsize

        small_trie = synamine.discover_variant_trie(_make_log())
        large_trie = synamine.discover_variant_trie(_make_dense_log())
        w_small, _ = _compute_figsize(small_trie)
        w_large, _ = _compute_figsize(large_trie)
        assert w_large > w_small

    def test_compute_figsize_bounded(self):
        from synamine.visualization.variant_trie import _compute_figsize

        trie = synamine.discover_variant_trie(_make_dense_log())
        w, h = _compute_figsize(trie)
        assert w <= 80.0
        assert h <= 50.0
        assert w >= 8.0
        assert h >= 5.0

    def test_adaptive_font_sizes(self):
        from synamine.visualization.variant_trie import _adaptive_font_sizes

        node_fs_small, edge_fs_small = _adaptive_font_sizes(5)
        node_fs_large, edge_fs_large = _adaptive_font_sizes(100)
        assert node_fs_small > node_fs_large
        assert edge_fs_small > edge_fs_large

    def test_dense_trie_renders_png(self):
        """Smoke test: dense trie produces a valid PNG without error."""
        from synamine.visualization.variant_trie import render_variant_trie_png

        trie = synamine.discover_variant_trie(_make_dense_log())
        data = render_variant_trie_png(trie)
        assert isinstance(data, bytes)
        assert len(data) > 0

    def test_imbalanced_trie_renders_svg(self):
        """Smoke test: imbalanced trie produces valid SVG without error."""
        from synamine.visualization.variant_trie import render_variant_trie_svg

        trie = synamine.discover_variant_trie(_make_imbalanced_log())
        svg = render_variant_trie_svg(trie)
        assert "<svg" in svg


class TestBoxNodeRendering:
    """Verify that nodes are rendered as boxes, not scatter points."""

    def test_no_scatter_in_axes(self):
        """Axes should contain FancyBboxPatch patches, not PathCollections."""
        from matplotlib.collections import PathCollection

        from synamine.visualization.variant_trie import render_variant_trie

        trie = synamine.discover_variant_trie(_make_log())
        ax = render_variant_trie(trie)
        scatter_artists = [c for c in ax.get_children() if isinstance(c, PathCollection)]
        assert len(scatter_artists) == 0

    def test_boxes_present_as_patches(self):
        from synamine.visualization.variant_trie import render_variant_trie

        trie = synamine.discover_variant_trie(_make_log())
        ax = render_variant_trie(trie)
        box_patches = [p for p in ax.patches if isinstance(p, FancyBboxPatch)]
        # At least root + some children
        assert len(box_patches) >= 3

    def test_text_artists_present(self):
        """Every box should have a corresponding text artist."""
        from synamine.visualization.variant_trie import render_variant_trie

        trie = synamine.discover_variant_trie(_make_log())
        ax = render_variant_trie(trie)
        box_patches = [p for p in ax.patches if isinstance(p, FancyBboxPatch)]
        # Filter out edge-label annotations (they use annotate, not ax.text)
        node_texts = [
            t
            for t in ax.texts
            if not t.get_text().endswith("%") and t.get_text() != "Variant Trie Dendrogram"
        ]
        assert len(node_texts) == len(box_patches)


class TestLabelStrategy:
    """Tests for the label_strategy parameter."""

    def test_default_strategy_is_auto(self):
        from synamine.visualization.variant_trie import render_variant_trie

        trie = synamine.discover_variant_trie(_make_log())
        ax = render_variant_trie(trie)
        assert ax is not None

    def test_truncate_strategy_renders_png(self):
        from synamine.visualization.variant_trie import render_variant_trie_png

        trie = synamine.discover_variant_trie(_make_dense_log())
        data = render_variant_trie_png(trie, label_strategy="truncate")
        assert isinstance(data, bytes)
        assert len(data) > 0

    def test_hide_strategy_renders_png(self):
        from synamine.visualization.variant_trie import render_variant_trie_png

        trie = synamine.discover_variant_trie(_make_imbalanced_log())
        data = render_variant_trie_png(trie, label_strategy="hide")
        assert isinstance(data, bytes)
        assert len(data) > 0

    def test_hide_abbreviates_low_frequency(self):
        """Hide strategy should produce shorter labels for rare nodes."""
        import matplotlib.pyplot as plt

        from synamine.visualization.variant_trie import (
            _MIN_LEAF_GAP,
            _adaptive_font_sizes,
            _compute_box_sizes,
            _layout_tree,
        )

        trie = synamine.discover_variant_trie(_make_imbalanced_log())
        positions: dict = {}
        edges: list = []
        labels: dict = {}
        colors: dict = {}
        node_counts: dict = {}
        root_count = trie.root.count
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
        node_fs, _ = _adaptive_font_sizes(num_leaves)
        fig, _ = plt.subplots(1, 1, figsize=(12, 8))
        dpi_x = width / 12.0
        dpi_y = 3.0 / 8.0

        auto_sizes = _compute_box_sizes(
            labels,
            node_fs,
            fig,
            dpi_x,
            dpi_y,
            "auto",
            root_count,
            node_counts,
        )
        hide_sizes = _compute_box_sizes(
            labels,
            node_fs,
            fig,
            dpi_x,
            dpi_y,
            "hide",
            root_count,
            node_counts,
        )
        plt.close(fig)

        # At least one node should have a shorter label with "hide"
        shorter_count = sum(
            1 for nid in labels if len(hide_sizes[nid][2]) < len(auto_sizes[nid][2])
        )
        assert shorter_count > 0

    def test_invalid_strategy_raises(self):
        import pytest

        from synamine.visualization.variant_trie import render_variant_trie

        trie = synamine.discover_variant_trie(_make_log())
        with pytest.raises(ValueError, match="Invalid label_strategy"):
            render_variant_trie(trie, label_strategy="bogus")

    def test_save_visualization_passes_strategy(self):
        trie = synamine.discover_variant_trie(_make_log())
        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
            synamine.save_visualization(trie, f.name, label_strategy="truncate")
            assert Path(f.name).stat().st_size > 0

    def test_truncate_strategy_renders_svg(self):
        from synamine.visualization.variant_trie import render_variant_trie_svg

        trie = synamine.discover_variant_trie(_make_dense_log())
        svg = render_variant_trie_svg(trie, label_strategy="truncate")
        assert "<svg" in svg

    def test_hide_strategy_renders_svg(self):
        from synamine.visualization.variant_trie import render_variant_trie_svg

        trie = synamine.discover_variant_trie(_make_imbalanced_log())
        svg = render_variant_trie_svg(trie, label_strategy="hide")
        assert "<svg" in svg


class TestPctReference:
    """Tests for the pct_reference parameter."""

    def test_absolute_renders(self):
        from synamine.visualization.variant_trie import render_variant_trie_png

        trie = synamine.discover_variant_trie(_make_log())
        data = render_variant_trie_png(trie, pct_reference="absolute")
        assert len(data) > 0

    def test_relative_renders(self):
        from synamine.visualization.variant_trie import render_variant_trie_png

        trie = synamine.discover_variant_trie(_make_log())
        data = render_variant_trie_png(trie, pct_reference="relative")
        assert len(data) > 0

    def test_relative_shows_branching_probability(self):
        """With 'relative', children of a branching node should sum to ~100%."""
        from synamine.visualization.variant_trie import render_variant_trie

        # _make_log: A->B->C (x2), A->B->D (x1) -- B branches into C(2) and D(1)
        trie = synamine.discover_variant_trie(_make_log())
        ax = render_variant_trie(trie, pct_reference="relative")
        # Collect all edge-label texts (they end with %)
        edge_texts = [t.get_text() for t in ax.texts if t.get_text().endswith("%")]
        # With relative mode, B->C should be 66.7% and B->D should be 33.3%
        assert "66.7%" in edge_texts
        assert "33.3%" in edge_texts

    def test_invalid_pct_reference_raises(self):
        import pytest

        from synamine.visualization.variant_trie import render_variant_trie

        trie = synamine.discover_variant_trie(_make_log())
        with pytest.raises(ValueError, match="Invalid pct_reference"):
            render_variant_trie(trie, pct_reference="bogus")

    def test_save_visualization_forwards_pct_reference(self):
        trie = synamine.discover_variant_trie(_make_log())
        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
            synamine.save_visualization(trie, f.name, pct_reference="relative")
            assert Path(f.name).stat().st_size > 0


class TestPetriNetViz:
    """Tests for Petri Net visualization."""

    def test_save_png(self):
        log = _make_log()
        net = synamine.discover_petri_net(log, algorithm="alpha")
        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
            synamine.save_visualization(net, f.name)
            assert Path(f.name).stat().st_size > 0

    def test_save_svg(self):
        log = _make_log()
        net = synamine.discover_petri_net(log, algorithm="alpha")
        with tempfile.NamedTemporaryFile(suffix=".svg", delete=False) as f:
            synamine.save_visualization(net, f.name)
            content = Path(f.name).read_text()
            assert "<svg" in content

    def test_dot_source(self):
        from synamine.visualization.petri_net import render_petri_net_dot

        log = _make_log()
        net = synamine.discover_petri_net(log, algorithm="alpha")
        dot = render_petri_net_dot(net)
        assert "digraph PetriNet" in dot
        # Should contain transitions
        assert "lightskyblue" in dot

    def test_render_png_bytes(self):
        from synamine.visualization.petri_net import render_petri_net_png

        log = _make_log()
        net = synamine.discover_petri_net(log, algorithm="alpha")
        data = render_petri_net_png(net)
        assert isinstance(data, bytes)
        assert len(data) > 0

    def test_render_svg_string(self):
        from synamine.visualization.petri_net import render_petri_net_svg

        log = _make_log()
        net = synamine.discover_petri_net(log, algorithm="alpha")
        svg = render_petri_net_svg(net)
        assert "<svg" in svg

    def test_initial_marking_highlighted(self):
        from synamine.visualization.petri_net import render_petri_net_dot

        log = _make_log()
        net = synamine.discover_petri_net(log, algorithm="alpha")
        dot = render_petri_net_dot(net)
        assert "palegreen" in dot

    def test_final_marking_highlighted(self):
        from synamine.visualization.petri_net import render_petri_net_dot

        log = _make_log()
        net = synamine.discover_petri_net(log, algorithm="alpha")
        dot = render_petri_net_dot(net)
        assert "lightsalmon" in dot


class TestProcessTreeViz:
    """Tests for Process Tree visualization."""

    def test_save_png(self):
        log = _make_log()
        tree = synamine.discover_process_tree(log)
        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
            synamine.save_visualization(tree, f.name)
            assert Path(f.name).stat().st_size > 0

    def test_save_svg(self):
        log = _make_log()
        tree = synamine.discover_process_tree(log)
        with tempfile.NamedTemporaryFile(suffix=".svg", delete=False) as f:
            synamine.save_visualization(tree, f.name)
            content = Path(f.name).read_text()
            assert "<svg" in content

    def test_dot_source(self):
        from synamine.visualization.process_tree import render_process_tree_dot

        log = _make_log()
        tree = synamine.discover_process_tree(log)
        dot = render_process_tree_dot(tree)
        assert "digraph ProcessTree" in dot
        # Should contain activity leaves
        assert "lightskyblue" in dot

    def test_render_png_bytes(self):
        from synamine.visualization.process_tree import render_process_tree_png

        log = _make_log()
        tree = synamine.discover_process_tree(log)
        data = render_process_tree_png(tree)
        assert isinstance(data, bytes)
        assert len(data) > 0

    def test_render_svg_string(self):
        from synamine.visualization.process_tree import render_process_tree_svg

        log = _make_log()
        tree = synamine.discover_process_tree(log)
        svg = render_process_tree_svg(tree)
        assert "<svg" in svg

    def test_operator_nodes_present(self):
        from synamine.visualization.process_tree import render_process_tree_dot

        log = _make_log()
        tree = synamine.discover_process_tree(log)
        dot = render_process_tree_dot(tree)
        # Operator nodes use lightyellow
        assert "lightyellow" in dot

    def test_tau_nodes_present(self):
        """Tau leaves should use the tau symbol."""
        from synamine.models.process_tree import Operator, ProcessTree
        from synamine.visualization.process_tree import render_process_tree_dot

        # Build a simple tree with tau
        loop = ProcessTree(operator=Operator.LOOP)
        loop.add_child(ProcessTree(label="A"))
        loop.add_child(ProcessTree())  # tau
        dot = render_process_tree_dot(loop)
        assert "\u03c4" in dot
