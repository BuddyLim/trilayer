from __future__ import annotations

import json
from typing import Any

import logfire

from trilayer.agents import PersonaContext, extract_agent, search_agent, summarize_agent
from trilayer.executor.adaptation import AdaptationTrigger
from trilayer.models.execution import (
    ExecutionRun,
    GraphMutation,
    NodeExecution,
    NodeExecutionStatus,
    RunStatus,
)
from trilayer.models.graph import EdgeSpec, GraphSpec, NodeSpec

AGENT_DISPATCH = {
    "search": search_agent,
    "extract": extract_agent,
    "summarize": summarize_agent,
}


class Executor:
    """Linear walker with adaptation support.

    Walks ExecutionGraph nodes in index order, dispatching each AGENT node
    to the corresponding pydantic-ai agent. After each node, evaluates output
    quality via AdaptationTrigger. On trigger, inserts a retry node, rewires
    edges, and logs a GraphMutation.
    """

    def __init__(self, trigger: AdaptationTrigger | None = None):
        self._trigger = trigger or AdaptationTrigger()

    async def run(self, spec: GraphSpec) -> tuple[ExecutionRun, list[NodeExecution], list[GraphMutation]]:
        execution_graph = spec.clone_to_execution_graph()
        run = ExecutionRun(spec_id=spec.id, graph_id=execution_graph.id)
        node_executions: list[NodeExecution] = []
        mutations: list[GraphMutation] = []
        current_input: dict[str, Any] = {"topic": spec.topic}

        with logfire.span(
            "executor.run",
            run_id=run.id,
            spec_id=spec.id,
            topic=spec.topic,
            persona=spec.persona,
            node_count=len(execution_graph.nodes),
            node_roles=[n.config.get("role") for n in execution_graph.nodes],
            edge_count=len(execution_graph.edges),
            edges=[(e.source_node_id, e.target_node_id) for e in execution_graph.edges],
        ):
            try:
                i = 0
                while i < len(execution_graph.nodes):
                    node = execution_graph.nodes[i]
                    role = node.config["role"]
                    node_input = current_input  # saved so retry node receives original input

                    deps = PersonaContext(
                        persona=spec.persona,
                        node_prompt=node.config.get("persona_prompt"),
                    )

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
                        result = await agent.run(prompt, deps=deps)
                        ne.output = result.output.model_dump()
                        ne.status = NodeExecutionStatus.COMPLETED
                        node_executions.append(ne)
                        current_input = ne.output

                    with logfire.span("executor.adaptation", node_id=node.id, role=role):
                        reason = await self._trigger.evaluate(role, ne.output)

                    if reason is not None:
                        with logfire.span(
                            "executor.mutation",
                            node_id=node.id,
                            reason=reason.value,
                            mutation_type="insert_node",
                        ):
                            before = execution_graph.model_dump()

                            retry_node = NodeSpec(
                                id=f"{node.id}_retry",
                                type=node.type,
                                config={
                                    **node.config,
                                    "description": f"Retry {role}: previous output was {reason.value}",
                                },
                            )
                            execution_graph.nodes.insert(i + 1, retry_node)

                            out_edge = next(
                                (e for e in execution_graph.edges if e.source_node_id == node.id),
                                None,
                            )
                            if out_edge is not None:
                                execution_graph.edges.remove(out_edge)
                                execution_graph.edges.append(
                                    EdgeSpec(
                                        source_node_id=node.id,
                                        target_node_id=retry_node.id,
                                        payload_type=out_edge.payload_type,
                                    )
                                )
                                execution_graph.edges.append(
                                    EdgeSpec(
                                        source_node_id=retry_node.id,
                                        target_node_id=out_edge.target_node_id,
                                        payload_type=out_edge.payload_type,
                                    )
                                )
                            else:
                                execution_graph.edges.append(
                                    EdgeSpec(
                                        source_node_id=node.id,
                                        target_node_id=retry_node.id,
                                        payload_type="RetryOutput",
                                    )
                                )

                            after = execution_graph.model_dump()
                            mutations.append(
                                GraphMutation(
                                    run_id=run.id,
                                    mutation_type="insert_node",
                                    target_node_id=retry_node.id,
                                    reason=reason,
                                    before=before,
                                    after=after,
                                )
                            )
                            current_input = node_input  # retry receives original node's input

                    i += 1

                run.status = RunStatus.COMPLETED
            except Exception:
                run.status = RunStatus.FAILED
                raise

        return run, node_executions, mutations
