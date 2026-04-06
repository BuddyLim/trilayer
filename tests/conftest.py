import os

import pytest

# Set before any trilayer.agents import — pydantic-ai checks for the key at Agent construction time.
os.environ.setdefault("ANTHROPIC_API_KEY", "test-key-not-used-in-tests")

from trilayer.agents import (
    ExtractResult,
    Paper,
    PaperExtraction,
    SearchResult,
    SummarizeResult,
)
from trilayer.planner import Planner


@pytest.fixture
def planner() -> Planner:
    return Planner()


@pytest.fixture
def spec(planner: Planner):
    return planner.plan("attention mechanisms in transformers")


@pytest.fixture
def execution_graph(spec):
    return spec.clone_to_execution_graph()


@pytest.fixture
def mock_search_output():
    return SearchResult(
        papers=[Paper(id="2301.00001", title="Test Paper", authors=["A. Author"], summary="Test abstract.")],
        query_used="attention mechanisms in transformers",
    )


@pytest.fixture
def mock_extract_output():
    return ExtractResult(
        extractions=[
            PaperExtraction(
                paper_id="2301.00001",
                key_contributions=["contribution 1", "contribution 2"],
                methodology="test methodology",
            )
        ],
        source_count=1,
    )


@pytest.fixture
def mock_summarize_output():
    return SummarizeResult(
        summary="Test research summary.",
        key_themes=["theme 1", "theme 2"],
        paper_count=1,
    )
