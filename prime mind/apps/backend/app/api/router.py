from fastapi import APIRouter

from app.api.auth import router as auth_router
from app.api.goals import router as goals_router
from app.api.tasks import router as tasks_router
from app.api.agents import router as agents_router
from app.api.memory import router as memory_router
from app.api.reports import router as reports_router
from app.api.dashboard import router as dashboard_router
from app.api.evaluation import router as evaluation_router
from app.api.workflow import router as workflow_router
from app.api.observability import router as observability_router
from app.api.knowledge_graph_api import router as knowledge_graph_router
from app.api.demo import router as demo_router
from app.api.advanced_reports import router as advanced_reports_router

api_router = APIRouter(prefix="/api/v1")

api_router.include_router(auth_router, prefix="/auth", tags=["Authentication"])
api_router.include_router(goals_router, prefix="/goals", tags=["Goals"])
api_router.include_router(tasks_router, prefix="/tasks", tags=["Tasks"])
api_router.include_router(agents_router, prefix="/agents", tags=["Agents"])
api_router.include_router(memory_router, prefix="/memory", tags=["Memory"])
api_router.include_router(reports_router, prefix="/reports", tags=["Reports"])
api_router.include_router(dashboard_router, prefix="/dashboard", tags=["Dashboard"])
api_router.include_router(evaluation_router, prefix="/evaluation", tags=["Evaluation"])
api_router.include_router(workflow_router, prefix="/workflow", tags=["Workflow"])
api_router.include_router(observability_router, prefix="/observability", tags=["Observability"])
api_router.include_router(knowledge_graph_router, prefix="/knowledge-graph", tags=["Knowledge Graph"])
api_router.include_router(demo_router, prefix="/demo", tags=["Demo"])
api_router.include_router(advanced_reports_router, prefix="/advanced-reports", tags=["Advanced Reports"])
