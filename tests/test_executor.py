from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from trilayer.agents import extract_agent, search_agent, summarize_agent
from trilayer.executor import Executor
from trilayer.executor.adaptation import AdaptationTrigger
from trilayer.models.execution import NodeExecutionStatus, RunStatus


def make_agent_result(output):
    """Create a mock agent result with a .output attribute."""
    r = MagicMock()
    r.output = output
    return r


@pytest.fixture(autouse=True)
def no_adaptation(monkeypatch):
    """Prevent real AdaptationTrigger LLM calls in existing executor tests."""
    monkeypatch.setattr(
        AdaptationTrigger,
        "evaluate",
        AsyncMock(return_value=None),
    )


@pytest.fixture
def patched_agents(mock_search_output, mock_extract_output, mock_summarize_output):
    """Patch .run on the actual agent instances so AGENT_DISPATCH dict is intercepted."""
    with (
        patch.object(search_agent, "run", AsyncMock(return_value=make_agent_result(mock_search_output))) as mock_search_run,
        patch.object(extract_agent, "run", AsyncMock(return_value=make_agent_result(mock_extract_output))) as mock_extract_run,
        patch.object(summarize_agent, "run", AsyncMock(return_value=make_agent_result(mock_summarize_output))) as mock_summarize_run,
    ):
        yield mock_search_run, mock_extract_run, mock_summarize_run


class TestExecutorDispatch:
    async def test_search_agent_called(self, spec, patched_agents):
        mock_search_run, _, _ = patched_agents
        await Executor().run(spec)
        mock_search_run.assert_called_once()

    async def test_extract_agent_called(self, spec, patched_agents):
        _, mock_extract_run, _ = patched_agents
        await Executor().run(spec)
        mock_extract_run.assert_called_once()

    async def test_summarize_agent_called(self, spec, patched_agents):
        _, _, mock_summarize_run = patched_agents
        await Executor().run(spec)
        mock_summarize_run.assert_called_once()


class TestExecutorLinearWalk:
    async def test_three_node_executions_returned(self, spec, patched_agents):
        run, executions, _ = await Executor().run(spec)
        assert len(executions) == 3

    async def test_nodes_execute_in_order(self, spec, patched_agents):
        _, executions, _ = await Executor().run(spec)
        assert [ne.node_id for ne in executions] == ["search", "extract", "summarize"]

    async def test_run_status_completed(self, spec, patched_agents):
        run, _, _ = await Executor().run(spec)
        assert run.status == RunStatus.COMPLETED

    async def test_run_links_to_spec(self, spec, patched_agents):
        run, _, _ = await Executor().run(spec)
        assert run.spec_id == spec.id


class TestExecutorOutputChaining:
    async def test_first_node_receives_topic(self, spec, patched_agents):
        mock_search_run, _, _ = patched_agents
        await Executor().run(spec)
        prompt = mock_search_run.call_args[0][0]
        assert spec.topic in prompt

    async def test_search_output_flows_to_extract(self, spec, patched_agents, mock_search_output):
        _, mock_extract_run, _ = patched_agents
        await Executor().run(spec)
        prompt = mock_extract_run.call_args[0][0]
        assert mock_search_output.query_used in prompt

    async def test_extract_output_flows_to_summarize(self, spec, patched_agents, mock_extract_output):
        _, _, mock_summarize_run = patched_agents
        await Executor().run(spec)
        prompt = mock_summarize_run.call_args[0][0]
        assert mock_extract_output.extractions[0].methodology in prompt


class TestExecutorNodeExecutionRecords:
    async def test_all_executions_completed(self, spec, patched_agents):
        _, executions, _ = await Executor().run(spec)
        assert all(ne.status == NodeExecutionStatus.COMPLETED for ne in executions)

    async def test_executions_have_input_and_output(self, spec, patched_agents):
        _, executions, _ = await Executor().run(spec)
        assert all(ne.input is not None for ne in executions)
        assert all(ne.output is not None for ne in executions)

    async def test_executions_link_to_run(self, spec, patched_agents):
        run, executions, _ = await Executor().run(spec)
        assert all(ne.run_id == run.id for ne in executions)
