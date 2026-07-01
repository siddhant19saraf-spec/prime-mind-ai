from pydantic import BaseModel
from typing import Optional
import uuid


class DashboardMetrics(BaseModel):
    total_goals: int
    active_goals: int
    completed_goals: int
    failed_goals: int
    total_tasks: int
    completed_tasks: int
    in_progress_tasks: int
    active_agents: int
    working_agents: int
    total_memories: int
    recent_reports: int
    avg_goal_progress: float
    business_health_score: float
    risk_alert_count: int


class DashboardResponse(BaseModel):
    metrics: DashboardMetrics
    goal_progress: list[dict]
    agent_status: list[dict]
    recent_tasks: list[dict]
    timeline: list[dict]
    risk_alerts: list[dict]
    recommendations: list[str]
    memory_insights: list[dict]
