"""BPMN 2.0 graph data model."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Any


class BpmnNodeType(Enum):
    TASK = auto()
    START_EVENT = auto()
    END_EVENT = auto()
    EXCLUSIVE_GATEWAY = auto()  # XOR
    PARALLEL_GATEWAY = auto()  # AND
    INCLUSIVE_GATEWAY = auto()  # OR
    INTERMEDIATE_EVENT = auto()
    SUB_PROCESS = auto()


@dataclass(frozen=True, slots=True)
class BpmnNode:
    id: str
    name: str
    node_type: BpmnNodeType
    properties: dict[str, Any] = field(default_factory=dict, compare=False)

    def __hash__(self) -> int:
        return hash(self.id)


@dataclass(frozen=True, slots=True)
class BpmnEdge:
    id: str
    source: BpmnNode
    target: BpmnNode
    name: str = ""
    condition: str | None = None

    def __hash__(self) -> int:
        return hash(self.id)


@dataclass
class BpmnGraph:
    name: str = ""
    nodes: set[BpmnNode] = field(default_factory=set)
    edges: set[BpmnEdge] = field(default_factory=set)

    @property
    def model_type(self) -> str:
        return "bpmn"

    def add_node(
        self, id: str, name: str, node_type: BpmnNodeType, **props: Any
    ) -> BpmnNode:
        node = BpmnNode(id=id, name=name, node_type=node_type, properties=props)
        self.nodes.add(node)
        return node

    def add_edge(
        self, id: str, source: BpmnNode, target: BpmnNode, **kwargs: Any
    ) -> BpmnEdge:
        edge = BpmnEdge(id=id, source=source, target=target, **kwargs)
        self.edges.add(edge)
        return edge

    def get_start_events(self) -> list[BpmnNode]:
        return [n for n in self.nodes if n.node_type == BpmnNodeType.START_EVENT]

    def get_end_events(self) -> list[BpmnNode]:
        return [n for n in self.nodes if n.node_type == BpmnNodeType.END_EVENT]

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "nodes": [
                {"id": n.id, "name": n.name, "type": n.node_type.name} for n in self.nodes
            ],
            "edges": [
                {"id": e.id, "source": e.source.id, "target": e.target.id} for e in self.edges
            ],
        }
