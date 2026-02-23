"""Petri net data model with full type safety."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Any


@dataclass(frozen=True, slots=True, eq=True)
class Place:
    name: str
    properties: dict[str, Any] = field(default_factory=dict, compare=False)

    def __hash__(self) -> int:
        return hash(self.name)


@dataclass(frozen=True, slots=True, eq=True)
class Transition:
    name: str
    label: str | None = None  # None = invisible/tau transition
    properties: dict[str, Any] = field(default_factory=dict, compare=False)

    @property
    def is_silent(self) -> bool:
        return self.label is None

    def __hash__(self) -> int:
        return hash(self.name)


class ArcDirection(Enum):
    PLACE_TO_TRANSITION = auto()
    TRANSITION_TO_PLACE = auto()


@dataclass(frozen=True, slots=True)
class Arc:
    source: Place | Transition
    target: Place | Transition
    weight: int = 1

    @property
    def direction(self) -> ArcDirection:
        if isinstance(self.source, Place) and isinstance(self.target, Transition):
            return ArcDirection.PLACE_TO_TRANSITION
        return ArcDirection.TRANSITION_TO_PLACE


@dataclass(frozen=True, slots=True)
class Marking:
    tokens: dict[Place, int] = field(default_factory=dict)

    def __getitem__(self, place: Place) -> int:
        return self.tokens.get(place, 0)

    def __contains__(self, place: object) -> bool:
        if not isinstance(place, Place):
            return False
        return place in self.tokens and self.tokens[place] > 0


@dataclass
class PetriNet:
    name: str = ""
    places: set[Place] = field(default_factory=set)
    transitions: set[Transition] = field(default_factory=set)
    arcs: set[Arc] = field(default_factory=set)
    initial_marking: Marking = field(default_factory=Marking)
    final_marking: Marking = field(default_factory=Marking)

    @property
    def model_type(self) -> str:
        return "petri_net"

    def add_place(self, name: str, **properties: Any) -> Place:
        p = Place(name=name, properties=properties)
        self.places.add(p)
        return p

    def add_transition(self, name: str, label: str | None = None, **properties: Any) -> Transition:
        t = Transition(name=name, label=label, properties=properties)
        self.transitions.add(t)
        return t

    def add_arc(
        self, source: Place | Transition, target: Place | Transition, weight: int = 1
    ) -> Arc:
        arc = Arc(source=source, target=target, weight=weight)
        self.arcs.add(arc)
        return arc

    def preset(self, node: Place | Transition) -> set[Place | Transition]:
        return {a.source for a in self.arcs if a.target == node}

    def postset(self, node: Place | Transition) -> set[Place | Transition]:
        return {a.target for a in self.arcs if a.source == node}

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "places": [p.name for p in self.places],
            "transitions": [{"name": t.name, "label": t.label} for t in self.transitions],
            "arcs": [
                {"source": a.source.name, "target": a.target.name, "weight": a.weight}
                for a in self.arcs
            ],
        }
