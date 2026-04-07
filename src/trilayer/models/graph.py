from __future__ import annotations

import copy
from datetime import UTC, datetime
from enum import Enum
from typing import Any
from uuid import uuid4

from pydantic import BaseModel, Field


class NodeType(str, Enum):
    AGENT = "agent"
    HUMAN_INPUT = "human_input"


class NodeSpec(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4()))
    type: NodeType
    config: dict[str, Any] = Field(default_factory=dict)


class EdgeSpec(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4()))
    source_node_id: str
    target_node_id: str
    # String descriptor of the payload type that flows through this edge.
    # e.g. "SearchResult", "ExtractResult". Full Pydantic enforcement deferred to Phase 3.
    payload_type: str


class GraphSpec(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4()))
    topic: str
    persona: str | None = None
    nodes: list[NodeSpec] = Field(default_factory=list)
    edges: list[EdgeSpec] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))

    def clone_to_execution_graph(self) -> ExecutionGraph:
        """Produce a mutable ExecutionGraph from this immutable GraphSpec.

        The returned graph is a deep copy — mutating its nodes or edges
        does not affect this GraphSpec.
        """
        return ExecutionGraph(
            spec_id=self.id,
            nodes=copy.deepcopy(self.nodes),
            edges=copy.deepcopy(self.edges),
        )


class ExecutionGraph(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4()))
    spec_id: str
    nodes: list[NodeSpec] = Field(default_factory=list)
    edges: list[EdgeSpec] = Field(default_factory=list)
