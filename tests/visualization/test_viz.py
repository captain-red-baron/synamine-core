import tempfile
from pathlib import Path

import pandas as pd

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
