from __future__ import annotations

from trilayer.models.graph import EdgeSpec, GraphSpec, NodeSpec, NodeType


class Planner:
    """Deterministic planner for Phase 1.

    Produces a fixed 3-node GraphSpec (Search → Extract → Summarize) for any topic.
    Persona detection and prompt crafting are handled by craft_node_prompts() in agents.
    LLM-driven planning is deferred to Phase 2+.
    """

    def plan(self, topic: str) -> GraphSpec:
        search_node = NodeSpec(
            id="search",
            type=NodeType.AGENT,
            config={"role": "search", "description": "Search arXiv for papers"},
        )
        extract_node = NodeSpec(
            id="extract",
            type=NodeType.AGENT,
            config={"role": "extract", "description": "Extract key contributions from papers"},
        )
        summarize_node = NodeSpec(
            id="summarize",
            type=NodeType.AGENT,
            config={"role": "summarize", "description": "Synthesize research summary"},
        )

        return GraphSpec(
            topic=topic,
            nodes=[search_node, extract_node, summarize_node],
            edges=[
                EdgeSpec(
                    source_node_id="search",
                    target_node_id="extract",
                    payload_type="SearchResult",
                ),
                EdgeSpec(
                    source_node_id="extract",
                    target_node_id="summarize",
                    payload_type="ExtractResult",
                ),
            ],
        )
