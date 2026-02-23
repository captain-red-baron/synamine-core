"""Shared visualization utilities."""

from __future__ import annotations

from pathlib import Path


def infer_format(path: str) -> str:
    """Infer output format from file extension."""
    suffix = Path(path).suffix.lower()
    formats = {
        ".png": "png",
        ".svg": "svg",
        ".pdf": "pdf",
        ".jpg": "jpg",
        ".jpeg": "jpg",
    }
    return formats.get(suffix, "png")
