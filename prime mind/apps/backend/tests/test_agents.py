"""Tests for agent implementations."""

import pytest
from unittest.mock import AsyncMock
from app.agents.executive_agent import ExecutiveAgent
from app.agents.planner_agent import PlannerAgent
from app.agents.research_agent import ResearchAgent
from app.agents.finance_agent import FinanceAgent
from app.agents.evaluation_agent import EvaluationAgent
from app.agents.reporting_agent import ReportingAgent
from app.agents.memory_agent import MemoryAgent


@pytest.fixture
def mock_session():
    return AsyncMock()


class TestExecutiveAgent:
    @pytest.mark.asyncio
    async def test_analyze_goal(self, mock_session):
        agent = ExecutiveAgent(mock_session)
        result = await agent.process({
            "type": "analyze_goal",
            "goal_title": "Reduce costs by 15%",
        })
        assert result["status"] == "success"
        assert "Reduce costs" in result["analysis"]


class TestPlannerAgent:
    @pytest.mark.asyncio
    async def test_create_plan(self, mock_session):
        agent = PlannerAgent(mock_session)
        result = await agent.process({
            "type": "create_plan",
            "goal_title": "Test Goal",
            "goal_description": "A test goal",
        })
        assert result["status"] == "success"
        assert len(result["tasks"]) > 0


class TestResearchAgent:
    @pytest.mark.asyncio
    async def test_research(self, mock_session):
        agent = ResearchAgent(mock_session)
        result = await agent.process({
            "type": "execute_task",
            "title": "Research market",
            "description": "Research the market",
        })
        assert result["status"] == "success"
        assert "output" in result


class TestFinanceAgent:
    @pytest.mark.asyncio
    async def test_analysis(self, mock_session):
        agent = FinanceAgent(mock_session)
        result = await agent.process({
            "type": "execute_task",
            "title": "Financial analysis",
        })
        assert result["status"] == "success"
        assert "metrics" in result


class TestEvaluationAgent:
    @pytest.mark.asyncio
    async def test_evaluate_goal(self, mock_session):
        agent = EvaluationAgent(mock_session)
        result = await agent.process({
            "type": "evaluate_goal",
            "goal_id": None,
        })
        assert result["status"] == "error"


class TestMemoryAgent:
    @pytest.mark.asyncio
    async def test_retrieve(self, mock_session):
        agent = MemoryAgent(mock_session)
        result = await agent.process({
            "type": "retrieve",
            "query": "test",
        })
        assert result["status"] == "success"
