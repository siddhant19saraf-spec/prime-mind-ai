import json
import logging
from sqlalchemy.ext.asyncio import AsyncSession
from google.adk.agents import Agent as AdkAgent

from app.agents.base_agent import BasePrimeMindAgent, AgentResponse
from app.agents.llm_utils import call_llm

logger = logging.getLogger(__name__)


_PLANNER_SYSTEM = """You are the PLANNER AGENT of PrimeMind AI.

Your role is to create dynamic DAG-based execution plans for business goals.

Rules:
- Decompose the goal into specific, actionable task nodes
- Infer dependencies automatically based on logical ordering
- Identify tasks that can run in parallel (same parallel_group)
- Set retry policies for fault-tolerant execution
- Assign each task to the optimal specialist agent
- Never use predefined workflows or templates — reason from scratch

Available agents: executive, research, finance, operations, evaluation, reporting, memory

Output format:
{
  "nodes": [
    {
      "id": "unique_node_id",
      "agent": "agent_name",
      "type": "research|analysis|evaluation|generation|execution",
      "title": "Short task title",
      "description": "What this task does",
      "order": 0-10,
      "dependencies": ["node_id_of_prerequisite"],
      "parallel_group": null or "group_name",
      "retry_on_fail": true/false,
      "max_retries": 1-3
    }
  ],
  "explanation": "Why this plan was chosen"
}
"""


_PLAN_PROMPT = """Goal title: {title}
Goal description: {description}

Create a DAG execution plan for this business goal.

Consider:
1. What research is needed first?
2. What analysis must happen in parallel?
3. What order dependencies exist?
4. Which specialist agents are needed?
5. Where should quality gates be placed?
6. What should be the final deliverable?

Generate between 5-10 task nodes. Assign each to the correct agent."""


class PlannerAgent(BasePrimeMindAgent):
    def __init__(self, session: AsyncSession):
        super().__init__(session, "planner")

    def _create_adk_agent(self) -> AdkAgent:
        return AdkAgent(
            name="planner_agent",
            model="gemini-2.0-flash",
            instruction=_PLANNER_SYSTEM,
            description="Planner agent that creates DAG execution plans",
        )

    async def plan(self, input_data: dict) -> AgentResponse:
        title = input_data.get("goal_title", input_data.get("title", "Unknown"))
        desc = input_data.get("goal_description", input_data.get("description", ""))

        prompt = _PLAN_PROMPT.format(title=title, description=desc or "(none provided)")
        llm_result = await call_llm(self.adk_agent, prompt)

        dag = self._extract_dag(llm_result)
        node_count = len(dag.get("nodes", []))
        agents_involved = list(set(n.get("agent", "") for n in dag.get("nodes", [])))
        parallel_groups = len(set(n.get("parallel_group") for n in dag.get("nodes", []) if n.get("parallel_group")))

        plan_summary = (
            f"DAG Plan for '{title}': {node_count} nodes, "
            f"{parallel_groups} parallel groups, {len(agents_involved)} agents involved"
        )

        await self._log_activity("info", plan_summary, {"dag": dag})

        return AgentResponse(
            status="success",
            output=llm_result,
            confidence=0.9,
            reasoning_summary=plan_summary,
            next_actions=[f"execute:{n['id']}" for n in dag.get("nodes", []) if not n.get("dependencies")],
            metadata={
                "node_count": node_count,
                "parallel_groups": parallel_groups,
                "agents_involved": agents_involved,
                "dag": dag,
            },
        )

    async def execute(self, input_data: dict) -> AgentResponse:
        title = input_data.get("title", "Unknown")
        desc = input_data.get("description", "")

        prompt = _PLAN_PROMPT.format(title=title, description=desc or "(none provided)")
        llm_result = await call_llm(self.adk_agent, prompt)
        dag = self._extract_dag(llm_result)

        tasks = []
        for node in dag.get("nodes", []):
            tasks.append({
                "id": node.get("id"),
                "title": node.get("title", ""),
                "description": node.get("description", ""),
                "type": node.get("type", "execution"),
                "assigned_agent": node.get("agent", "research"),
                "order": node.get("order", 0),
                "dependencies": node.get("dependencies", []),
                "parallel_group": node.get("parallel_group"),
                "retry_on_fail": node.get("retry_on_fail", False),
                "max_retries": node.get("max_retries", 1),
                "input": node.get("description", ""),
            })

        return AgentResponse(
            status="success",
            output=f"Generated {len(tasks)} tasks for: {title}",
            confidence=0.9,
            reasoning_summary=f"Created execution plan with {len(tasks)} tasks across {len(set(n['agent'] for n in dag.get('nodes', [])))} agents",
            next_actions=[f"executive:initiate:{title}"],
            metadata={
                "tasks": tasks,
                "explanation": dag.get("explanation", ""),
            },
        )

    async def reflect(self, input_data: dict) -> AgentResponse:
        dag_json = input_data.get("dag", "{}")
        try:
            dag = json.loads(dag_json) if isinstance(dag_json, str) else dag_json
            node_count = len(dag.get("nodes", []))
        except (json.JSONDecodeError, TypeError):
            node_count = 0

        prompt = f"Review this DAG execution plan and suggest optimizations:\n\n{json.dumps(dag, indent=2) if node_count else 'No DAG data'}\n\nProvide analysis of potential bottlenecks, parallelization opportunities, and suggestions."
        llm_result = await call_llm(self.adk_agent, prompt)

        return AgentResponse(
            status="success",
            output=llm_result or f"Plan reflection complete. {node_count} nodes in DAG.",
            confidence=0.85,
            reasoning_summary=f"DAG plan with {node_count} nodes reviewed for optimization",
        )

    async def _handle_custom(self, input_data: dict) -> AgentResponse:
        if input_data.get("type") == "create_plan":
            return await self.execute(input_data)
        return AgentResponse(status="success", output="Planner processed request", confidence=0.8)

    def _extract_dag(self, llm_output: str) -> dict:
        if not llm_output:
            return {"nodes": [], "explanation": ""}
        try:
            start = llm_output.index("{")
            end = llm_output.rindex("}") + 1
            parsed = json.loads(llm_output[start:end])
            return {
                "nodes": parsed.get("nodes", []),
                "explanation": parsed.get("explanation", ""),
            }
        except (ValueError, json.JSONDecodeError):
            return {"nodes": [], "explanation": llm_output[:200]}
