import os

os.environ.setdefault("ANTHROPIC_API_KEY", "test-key-not-used-in-tests")

from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from trilayer.executor.adaptation import (
    AdaptationDecision,
    AdaptationTrigger,
    adaptation_judge,
)
from trilayer.models.execution import MutationReason


def make_judge_result(reason, explanation="test explanation"):
    r = MagicMock()
    r.output = AdaptationDecision(reason=reason, explanation=explanation)
    return r


def search_output(paper_count: int) -> dict:
    return {
        "papers": [{"id": f"id{i}", "title": f"T{i}", "authors": [], "summary": ""} for i in range(paper_count)],
        "query_used": "test query",
    }


class TestThresholdCheck:
    def test_empty_papers_triggers_insufficient_results(self):
        result = AdaptationTrigger().check_threshold("search", search_output(0))
        assert result == MutationReason.INSUFFICIENT_RESULTS

    def test_one_paper_triggers_insufficient_results(self):
        result = AdaptationTrigger().check_threshold("search", search_output(1))
        assert result == MutationReason.INSUFFICIENT_RESULTS

    def test_two_papers_passes_threshold(self):
        result = AdaptationTrigger().check_threshold("search", search_output(2))
        assert result is None

    def test_three_papers_passes_threshold(self):
        result = AdaptationTrigger().check_threshold("search", search_output(3))
        assert result is None

    def test_non_search_role_always_passes(self):
        result = AdaptationTrigger().check_threshold("summarize", {})
        assert result is None


class TestJudge:
    async def test_judge_returns_low_confidence(self):
        with patch.object(adaptation_judge, "run", AsyncMock(return_value=make_judge_result(MutationReason.LOW_CONFIDENCE))):
            decision = await AdaptationTrigger().judge("summarize", {"summary": "weak"})
        assert decision.reason == MutationReason.LOW_CONFIDENCE

    async def test_judge_returns_none_for_good_output(self):
        with patch.object(adaptation_judge, "run", AsyncMock(return_value=make_judge_result(None))):
            decision = await AdaptationTrigger().judge("summarize", {"summary": "strong"})
        assert decision.reason is None


class TestEvaluate:
    async def test_evaluate_threshold_fires_skips_judge(self):
        with patch.object(adaptation_judge, "run", AsyncMock()) as mock_judge:
            result = await AdaptationTrigger().evaluate("search", search_output(0))
        assert result == MutationReason.INSUFFICIENT_RESULTS
        mock_judge.assert_not_called()

    async def test_evaluate_passes_to_judge_when_threshold_ok(self):
        with patch.object(adaptation_judge, "run", AsyncMock(return_value=make_judge_result(MutationReason.LOW_CONFIDENCE))):
            result = await AdaptationTrigger().evaluate("search", search_output(2))
        assert result == MutationReason.LOW_CONFIDENCE

    async def test_evaluate_returns_none_when_judge_clean(self):
        with patch.object(adaptation_judge, "run", AsyncMock(return_value=make_judge_result(None))):
            result = await AdaptationTrigger().evaluate("search", search_output(2))
        assert result is None
