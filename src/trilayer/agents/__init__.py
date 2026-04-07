from __future__ import annotations

import json
import os

import arxiv
from pydantic import BaseModel
from pydantic_ai import Agent
from pydantic_ai.tools import RunContext


MODEL = os.getenv("TRILAYER_MODEL", "anthropic:claude-sonnet-4-6")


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

search_agent: Agent[None, SearchResult] = Agent(  # type: ignore[type-arg]
    model="anthropic:claude-sonnet-4-6",
    output_type=SearchResult,
    system_prompt=(
        "You are a research assistant specializing in academic literature. "
        "Search arXiv for papers relevant to the given topic and return structured results."
    ),
)


@search_agent.tool
async def arxiv_search(ctx: RunContext[None], query: str, max_results: int = 5) -> str:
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


extract_agent: Agent[None, ExtractResult] = Agent(
    model=MODEL,
    output_type=ExtractResult,
    system_prompt=(
        "You are a research analyst. "
        "Extract key contributions and methodology from the provided papers."
    ),
)

summarize_agent: Agent[None, SummarizeResult] = Agent(
    model=MODEL,
    output_type=SummarizeResult,
    system_prompt=(
        "You are a research synthesizer. "
        "Produce a coherent summary of the key themes and findings across multiple papers."
    ),
)
