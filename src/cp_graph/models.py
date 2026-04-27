from dataclasses import asdict, dataclass, field
from typing import Dict, List


@dataclass
class GraphNode:
    id: int
    type: str
    label: str
    features: List[float] = field(default_factory=list)
    meta: Dict = field(default_factory=dict)
    features: List[float] = field(default_factory=list)
    meta: Dict = field(default_factory=dict)
    features: List[float] = field(default_factory=list)
    meta: Dict = field(default_factory=dict)
    features: List[float] = field(default_factory=list)
    meta: Dict = field(default_factory=dict)
    features: List[float] = field(default_factory=list)
    meta: Dict = field(default_factory=dict)
    features: List[float] = field(default_factory=list)
    meta: Dict = field(default_factory=dict)
    features: List[float] = field(default_factory=list)
    meta: Dict = field(default_factory=dict)
    features: List[float] = field(default_factory=list)
    meta: Dict = field(default_factory=dict)
    features: List[float] = field(default_factory=list)
    meta: Dict = field(default_factory=dict)


@dataclass
class GraphEdge:
    src: int
    dst: int
    relation: str


@dataclass
class MultiRelGraph:
    nodes: List[GraphNode]
    edges: List[GraphEdge]

    def to_dict(self) -> Dict:
        return {
            "nodes": [asdict(n) for n in self.nodes],
            "edges": [asdict(e) for e in self.edges],
            "meta": {
                "node_count": len(self.nodes),
                "edge_count": len(self.edges),
            },
        }
