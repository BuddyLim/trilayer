from __future__ import annotations

from datetime import UTC, datetime
from enum import Enum
from typing import Any
from uuid import uuid4

from pydantic import BaseModel, Field


class MutationReason(str, Enum):
    INSUFFICIENT_RESULTS = "insufficient_results"
    LOW_CONFIDENCE = "low_confidence"
    AMBIGUOUS_QUERY = "ambiguous_query"
    HUMAN_CLARIFICATION_REQUIRED = "human_clarification_required"


class RunStatus(str, Enum):
    RUNNING = "running"
    SUSPENDED = "suspended"
    RESUMED = "resumed"
    COMPLETED = "completed"
    FAILED = "failed"


class NodeExecutionStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class ExecutionRun(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4()))
    spec_id: str
    graph_id: str
    status: RunStatus = RunStatus.RUNNING
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    resumed_at: datetime | None = None


class NodeExecution(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4()))
    run_id: str
    node_id: str
    status: NodeExecutionStatus = NodeExecutionStatus.PENDING
    input: dict[str, Any] | None = None
    output: dict[str, Any] | None = None
    retries: int = 0


class HumanInputRequest(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4()))
    node_execution_id: str
    prompt: str
    response: str | None = None
    resolved_at: datetime | None = None


class GraphMutation(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4()))
    run_id: str
    # Describes the operation: "insert_node", "remove_node", "rewire_edge"
    mutation_type: str
    target_node_id: str
    reason: MutationReason
    # JSON snapshots of ExecutionGraph before and after mutation
    before: dict[str, Any]
    after: dict[str, Any]
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
