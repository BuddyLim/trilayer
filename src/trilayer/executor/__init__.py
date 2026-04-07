from __future__ import annotations

import json
from typing import Any

import logfire

from trilayer.agents import extract_agent, search_agent, summarize_agent
from trilayer.models.execution import (
    ExecutionRun,
    NodeExecution,
    NodeExecutionStatus,
    RunStatus,
)
from trilayer.models.graph import GraphSpec

AGENT_DISPATCH = {
    "search": search_agent,
    "extract": extract_agent,
    "summarize": summarize_agent,
}


class Executor:
    """Linear walker for Phase 1.

    Walks ExecutionGraph nodes in list order, dispatching each AGENT node
    to the corresponding pydantic-ai agent. Chains outputs: each node's
    output dict becomes the next node's input.
    """

    async def run(self, spec: GraphSpec) -> tuple[ExecutionRun, list[NodeExecution]]:
        execution_graph = spec.clone_to_execution_graph()
        run = ExecutionRun(spec_id=spec.id, graph_id=execution_graph.id)
        node_executions: list[NodeExecution] = []
        current_input: dict[str, Any] = {"topic": spec.topic}

        with logfire.span(
            "executor.run",
            run_id=run.id,
            spec_id=spec.id,
            topic=spec.topic,
            node_count=len(execution_graph.nodes),
            node_roles=[n.config.get("role") for n in execution_graph.nodes],
            edge_count=len(execution_graph.edges),
            edges=[(e.source_node_id, e.target_node_id) for e in execution_graph.edges],
        ):
            try:
                for node in execution_graph.nodes:
                    role = node.config["role"]
                    with logfire.span("executor.node", node_id=node.id, role=role):
                        ne = NodeExecution(
                            run_id=run.id,
                            node_id=node.id,
                            status=NodeExecutionStatus.RUNNING,
                            input=current_input,
                        )
                        agent = AGENT_DISPATCH[role]
                        prompt = (
                            f"{node.config['description']}\n\n"
                            f"Input:\n{json.dumps(current_input, indent=2)}"
                        )
                        result = await agent.run(prompt)
                        ne.output = result.output.model_dump()
                        ne.status = NodeExecutionStatus.COMPLETED
                        node_executions.append(ne)
                        current_input = ne.output

                run.status = RunStatus.COMPLETED
            except Exception:
                run.status = RunStatus.FAILED
                raise

        return run, node_executions
