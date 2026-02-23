"""Base visualizer protocol."""

from __future__ import annotations

from typing import Protocol


class Visualizer(Protocol):
    """Protocol for model visualizers."""

    def render(self) -> bytes:
        """Render the visualization to PNG bytes."""
        ...

    def render_svg(self) -> str:
        """Render the visualization to SVG string."""
        ...

    def save(self, path: str) -> None:
        """Save the visualization to a file."""
        ...
