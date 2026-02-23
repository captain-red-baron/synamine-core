"""Directly-Follows Graph data model."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class DirectlyFollowsGraph:
    """A graph of directly-follows relations between activities.

    Each edge (A, B) with count N means activity B directly followed
    activity A in N traces.
    """

    edges: dict[tuple[str, str], int] = field(default_factory=dict)
    start_activities: dict[str, int] = field(default_factory=dict)
    end_activities: dict[str, int] = field(default_factory=dict)

    @property
    def model_type(self) -> str:
        return "dfg"

    @property
    def activities(self) -> set[str]:
        acts: set[str] = set()
        for src, tgt in self.edges:
            acts.add(src)
            acts.add(tgt)
        return acts | set(self.start_activities) | set(self.end_activities)

    def add_edge(self, source: str, target: str, count: int = 1) -> None:
        key = (source, target)
        self.edges[key] = self.edges.get(key, 0) + count

    def get_successors(self, activity: str) -> dict[str, int]:
        return {tgt: c for (src, tgt), c in self.edges.items() if src == activity}

    def get_predecessors(self, activity: str) -> dict[str, int]:
        return {src: c for (src, tgt), c in self.edges.items() if tgt == activity}

    def filter_by_frequency(self, min_count: int) -> DirectlyFollowsGraph:
        return DirectlyFollowsGraph(
            edges={k: v for k, v in self.edges.items() if v >= min_count},
            start_activities=self.start_activities.copy(),
            end_activities=self.end_activities.copy(),
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "edges": {f"{s}->{t}": c for (s, t), c in self.edges.items()},
            "start_activities": self.start_activities,
            "end_activities": self.end_activities,
        }
