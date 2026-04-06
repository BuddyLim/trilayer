import pytest

from trilayer.planner import Planner


@pytest.fixture
def planner() -> Planner:
    return Planner()


@pytest.fixture
def spec(planner: Planner):
    return planner.plan("attention mechanisms in transformers")
