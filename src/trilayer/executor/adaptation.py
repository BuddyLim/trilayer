from __future__ import annotations

import json
from typing import Any

import logfire
from pydantic import BaseModel
from pydantic_ai import Agent

from trilayer.agents import MODEL
from trilayer.models.execution import MutationReason

MIN_SEARCH_RESULTS = 2  # Fast-path threshold: fewer papers → INSUFFICIENT_RESULTS


class AdaptationDecision(BaseModel):
    reason: MutationReason | None  # None = no mutation needed
    explanation: str


adaptation_judge: Agent[None, AdaptationDecision] = Agent(
    model=MODEL,
    output_type=AdaptationDecision,
    system_prompt=(
        "You are a research quality evaluator. "
        "Given the output of a research pipeline node, assess whether it is sufficient. "
        "Return reason=null if output is acceptable. "
        "Return a MutationReason if the output is weak and warrants graph adaptation. "
        "Possible reasons: insufficient_results, low_confidence, ambiguous_query, human_clarification_required."
    ),
)


class AdaptationTrigger:
    """Two-stage evaluator: fast-path threshold check → LLM judge fallback.

    check_threshold fires synchronously with no LLM cost.
    judge calls the LLM only when the threshold passes.
    evaluate orchestrates both stages.
    """

    def check_threshold(self, role: str, output: dict[str, Any]) -> MutationReason | None:
        """Sync fast-path. Returns a MutationReason if threshold violated, else None."""
        with logfire.span("adaptation.threshold", role=role):
            if role == "search":
                papers = output.get("papers", [])
                if len(papers) < MIN_SEARCH_RESULTS:
                    logfire.info("threshold triggered", reason="insufficient_results", paper_count=len(papers))
                    return MutationReason.INSUFFICIENT_RESULTS
            return None

    async def judge(self, role: str, output: dict[str, Any]) -> AdaptationDecision:
        """LLM fallback. Always calls adaptation_judge."""
        with logfire.span("adaptation.judge", role=role):
            prompt = f"Node role: {role}\n\nOutput:\n{json.dumps(output, indent=2)}"
            result = await adaptation_judge.run(prompt)
            return result.output

    async def evaluate(self, role: str, output: dict[str, Any]) -> MutationReason | None:
        """Two-stage evaluation: threshold first, judge only if threshold passes."""
        with logfire.span("adaptation.evaluate", role=role):
            threshold_result = self.check_threshold(role, output)
            if threshold_result is not None:
                return threshold_result
            decision = await self.judge(role, output)
            return decision.reason
