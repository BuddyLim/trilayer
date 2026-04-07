from __future__ import annotations

import asyncio
import json
import os
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

import arxiv
import logfire
from pydantic import BaseModel
from pydantic_ai import Agent
from pydantic_ai.tools import RunContext

if TYPE_CHECKING:
    from trilayer.models.graph import GraphSpec


MODEL = os.getenv("TRILAYER_MODEL", "anthropic:claude-haiku-4-5")


# --- Persona ---


@dataclass
class PersonaContext:
    persona: str | None = None
    node_prompt: str | None = None  # crafted per-node system prompt (overrides static fallback)


_PERSONA_DESCRIPTIONS: dict[str, str] = {
    "swe": (
        "an experienced software engineer who thinks in terms of systems, APIs, and trade-offs "
        "— not academic formalism"
    ),
}

def _persona_system_prompt(ctx: RunContext[PersonaContext]) -> str | None:
    return ctx.deps.node_prompt  # crafted prompt or None


# --- Output models ---


class Paper(BaseModel):
    id: str
    title: str
    authors: list[str]
    summary: str
    pdf_url: str | None = None


class SearchResult(BaseModel):
    papers: list[Paper]
    query_used: str


class PaperExtraction(BaseModel):
    paper_id: str
    key_contributions: list[str]
    methodology: str


class ExtractResult(BaseModel):
    extractions: list[PaperExtraction]
    source_count: int


class SummarizeResult(BaseModel):
    summary: str
    key_themes: list[str]
    paper_count: int


# --- Agents ---


search_agent: Agent[PersonaContext, SearchResult] = Agent(
    model=MODEL,
    deps_type=PersonaContext,
    output_type=SearchResult,
    system_prompt=(
        "You are a research assistant specializing in academic literature. "
        "Search arXiv for papers relevant to the given topic and return structured results."
    ),
)
search_agent.system_prompt(_persona_system_prompt)


@search_agent.tool
async def arxiv_search(ctx: RunContext[PersonaContext], query: str, max_results: int = 5) -> str:
    """Search arXiv for papers matching the query. Returns a JSON list of papers."""
    client = arxiv.Client(delay_seconds=1.0, num_retries=3)
    search = arxiv.Search(
        query=query,
        max_results=max_results,
        sort_by=arxiv.SortCriterion.Relevance,
    )
    papers = []
    for result in client.results(search):
        papers.append(
            {
                "id": result.entry_id,
                "title": result.title,
                "authors": [a.name for a in result.authors[:3]],
                "summary": result.summary[:500],
                "pdf_url": result.pdf_url,
            }
        )
    return json.dumps(papers)


extract_agent: Agent[PersonaContext, ExtractResult] = Agent(
    model=MODEL,
    deps_type=PersonaContext,
    output_type=ExtractResult,
    system_prompt=(
        "You are a research analyst. "
        "Extract key contributions and methodology from the provided papers."
    ),
)
extract_agent.system_prompt(_persona_system_prompt)


summarize_agent: Agent[PersonaContext, SummarizeResult] = Agent(
    model=MODEL,
    deps_type=PersonaContext,
    output_type=SummarizeResult,
    system_prompt=(
        "You are a research synthesizer. "
        "Produce a coherent summary of the key themes and findings across multiple papers."
    ),
)
summarize_agent.system_prompt(_persona_system_prompt)


# --- Persona classifier ---


class PersonaClassification(BaseModel):
    persona: str | None  # "swe" or None


persona_classifier: Agent[None, PersonaClassification] = Agent(
    model=MODEL,
    output_type=PersonaClassification,
    system_prompt=(
        "Classify the most relevant reader persona for a research topic. "
        "Return persona='swe' if the topic is primarily about software engineering, "
        "systems, algorithms, machine learning, or computer science. "
        "Return persona=null for all other domains (biology, physics, economics, medicine, etc.). "
        "Return only the classification — no explanation."
    ),
)


async def _classify_persona(topic: str) -> str | None:
    with logfire.span("persona.classify", topic=topic):
        result = await persona_classifier.run(f"Topic: {topic}")
        persona = result.output.persona
        logfire.info("persona classified", topic=topic, persona=persona)
        return persona


# --- Prompt crafter ---


class CraftedPrompt(BaseModel):
    system_prompt: str


prompt_crafter: Agent[None, CraftedPrompt] = Agent(
    model=MODEL,
    output_type=CraftedPrompt,
    system_prompt=(
        "You write tight, working-level system prompts for AI research pipeline agents. "
        "Given a topic, node role, and target persona, produce a system prompt that is:\n"
        "- Specific to this topic (not a generic persona blurb)\n"
        "- Framed for what the node actually does (search / extract / summarize)\n"
        "- 3-5 sentences max\n"
        "- Written as a direct instruction to the agent, not a description of it\n"
        "Output only the system prompt text — no preamble, no quotes, no explanation."
    ),
)


_ROLE_DESCRIPTIONS = {
    "search": "finds relevant academic papers on the topic",
    "extract": "extracts key contributions and methodology from papers",
    "summarize": "synthesizes findings into a coherent summary",
}


async def craft_node_prompts(spec: GraphSpec) -> None:
    """Detect persona (if not set) then generate topic- and role-specific system prompts.

    Step 1: classify topic → persona via LLM if spec.persona is None.
    Step 2: fan out prompt crafting concurrently across all nodes.
    Mutates spec.persona and node.config["persona_prompt"] in place.
    No-op if persona is undetected or topic is outside known domains.
    """
    with logfire.span("persona.craft_node_prompts", topic=spec.topic):
        if spec.persona is None:
            spec.persona = await _classify_persona(spec.topic)
        if not spec.persona:
            logfire.info("no persona detected — skipping prompt crafting", topic=spec.topic)
            return

        persona_desc = _PERSONA_DESCRIPTIONS.get(spec.persona, spec.persona)

        async def _craft_one(node) -> None:
            role = node.config.get("role")
            if not role:
                return
            role_desc = _ROLE_DESCRIPTIONS.get(role, role)
            user_prompt = (
                f"Topic: {spec.topic}\n"
                f"Role: {role} — this agent {role_desc}\n"
                f"Persona: {persona_desc}\n\n"
                f"Write the system prompt."
            )
            with logfire.span("persona.craft_one", role=role, persona=spec.persona):
                result = await prompt_crafter.run(user_prompt)
                node.config["persona_prompt"] = result.output.system_prompt
                logfire.info(
                    "node prompt crafted",
                    role=role,
                    persona=spec.persona,
                    prompt_preview=result.output.system_prompt[:120],
                )

        await asyncio.gather(*[_craft_one(node) for node in spec.nodes])
