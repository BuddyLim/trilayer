from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from trilayer.agents import extract_agent, search_agent, summarize_agent
from trilayer.executor import Executor
from trilayer.executor.adaptation import AdaptationTrigger
from trilayer.models.execution import MutationReason


def make_agent_result(output):
    r = MagicMock()
    r.output = output
    return r


@pytest.fixture
def patched_agents(mock_search_output, mock_extract_output, mock_summarize_output):
    with (
        patch.object(search_agent, "run", AsyncMock(return_value=make_agent_result(mock_search_output))),
        patch.object(extract_agent, "run", AsyncMock(return_value=make_agent_result(mock_extract_output))),
        patch.object(summarize_agent, "run", AsyncMock(return_value=make_agent_result(mock_summarize_output))),
    ):
        yield


@pytest.fixture
def trigger_on_search(monkeypatch):
    """Trigger INSUFFICIENT_RESULTS on first evaluate() call, None on subsequent calls."""
    side_effects = [
        MutationReason.INSUFFICIENT_RESULTS,
        None,
        None,
        None,
    ]
    monkeypatch.setattr(AdaptationTrigger, "evaluate", AsyncMock(side_effect=side_effects))


@pytest.fixture
def no_trigger(monkeypatch):
    """All evaluate() calls return None — no mutation."""
    monkeypatch.setattr(AdaptationTrigger, "evaluate", AsyncMock(return_value=None))


class TestExecutorMutation:
    async def test_one_mutation_logged(self, spec, patched_agents, trigger_on_search):
        _, _, mutations = await Executor().run(spec)
        assert len(mutations) == 1

    async def test_mutation_reason_correct(self, spec, patched_agents, trigger_on_search):
        _, _, mutations = await Executor().run(spec)
        assert mutations[0].reason == MutationReason.INSUFFICIENT_RESULTS

    async def test_mutation_type_is_insert_node(self, spec, patched_agents, trigger_on_search):
        _, _, mutations = await Executor().run(spec)
        assert mutations[0].mutation_type == "insert_node"

    async def test_before_snapshot_has_three_nodes(self, spec, patched_agents, trigger_on_search):
        _, _, mutations = await Executor().run(spec)
        assert len(mutations[0].before["nodes"]) == 3

    async def test_after_snapshot_has_four_nodes(self, spec, patched_agents, trigger_on_search):
        _, _, mutations = await Executor().run(spec)
        assert len(mutations[0].after["nodes"]) == 4

    async def test_after_snapshot_has_three_edges(self, spec, patched_agents, trigger_on_search):
        _, _, mutations = await Executor().run(spec)
        assert len(mutations[0].after["edges"]) == 3

    async def test_retry_node_executed(self, spec, patched_agents, trigger_on_search):
        _, executions, _ = await Executor().run(spec)
        assert len(executions) == 4

    async def test_retry_node_id_contains_retry(self, spec, patched_agents, trigger_on_search):
        _, executions, _ = await Executor().run(spec)
        assert "retry" in executions[1].node_id

    async def test_retry_node_receives_original_input(self, spec, patched_agents, trigger_on_search):
        _, executions, _ = await Executor().run(spec)
        assert executions[1].input == executions[0].input

    async def test_mutation_links_to_run(self, spec, patched_agents, trigger_on_search):
        run, _, mutations = await Executor().run(spec)
        assert mutations[0].run_id == run.id


class TestExecutorNoMutation:
    async def test_empty_mutations_list(self, spec, patched_agents, no_trigger):
        _, _, mutations = await Executor().run(spec)
        assert len(mutations) == 0

    async def test_three_node_executions_only(self, spec, patched_agents, no_trigger):
        _, executions, _ = await Executor().run(spec)
        assert len(executions) == 3
