"""Process tree data model."""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class Operator(Enum):
    SEQUENCE = "->"
    XOR = "X"
    PARALLEL = "+"
    LOOP = "*"
    OR = "O"

    def __str__(self) -> str:
        return self.value


@dataclass
class ProcessTree:
    operator: Operator | None = None
    label: str | None = None  # Activity name for leaf; None = tau
    parent: ProcessTree | None = field(default=None, repr=False, compare=False)
    children: list[ProcessTree] = field(default_factory=list)

    @property
    def is_leaf(self) -> bool:
        return self.operator is None

    @property
    def is_tau(self) -> bool:
        return self.is_leaf and self.label is None

    @property
    def model_type(self) -> str:
        return "process_tree"

    def add_child(self, child: ProcessTree) -> None:
        child.parent = self
        self.children.append(child)

    def leaves(self) -> Iterator[ProcessTree]:
        if self.is_leaf:
            yield self
        else:
            for child in self.children:
                yield from child.leaves()

    def __repr__(self) -> str:
        if self.is_leaf:
            return self.label if self.label else "tau"
        child_repr = ", ".join(repr(c) for c in self.children)
        return f"{self.operator}({child_repr})"

    def to_dict(self) -> dict[str, Any]:
        if self.is_leaf:
            return {"label": self.label}
        return {
            "operator": str(self.operator),
            "children": [c.to_dict() for c in self.children],
        }
