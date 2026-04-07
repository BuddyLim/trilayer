import os

os.environ.setdefault("ANTHROPIC_API_KEY", "test-key-not-used-in-tests")

from unittest.mock import AsyncMock, MagicMock, patch

from typer.testing import CliRunner

from trilayer.agents import (
    ExtractResult,
    Paper,
    PaperExtraction,
    SearchResult,
    SummarizeResult,
    extract_agent,
    search_agent,
    summarize_agent,
)
from trilayer.cli import app


def make_agent_result(output):
    r = MagicMock()
    r.output = output
    return r


class TestRunCommand:
    def test_run_prints_summary(self):
        search_out = SearchResult(
            papers=[Paper(id="2301.00001", title="Test Paper", authors=["A. Author"], summary="Abstract.")],
            query_used="test topic",
        )
        extract_out = ExtractResult(
            extractions=[
                PaperExtraction(
                    paper_id="2301.00001",
                    key_contributions=["contribution 1"],
                    methodology="test methodology",
                )
            ],
            source_count=1,
        )
        summarize_out = SummarizeResult(
            summary="Test summary text",
            key_themes=["theme1", "theme2"],
            paper_count=1,
        )

        with (
            patch.object(search_agent, "run", AsyncMock(return_value=make_agent_result(search_out))),
            patch.object(extract_agent, "run", AsyncMock(return_value=make_agent_result(extract_out))),
            patch.object(summarize_agent, "run", AsyncMock(return_value=make_agent_result(summarize_out))),
        ):
            result = CliRunner().invoke(app, ["run", "test topic"])

        assert result.exit_code == 0, f"CLI exited with {result.exit_code}:\n{result.output}"
        assert "Test summary text" in result.output

    def test_run_missing_api_key_exits_nonzero(self, monkeypatch):
        monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
        result = CliRunner().invoke(app, ["run", "test topic"])
        assert result.exit_code != 0
