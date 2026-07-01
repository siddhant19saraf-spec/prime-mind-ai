from pydantic import BaseModel
from typing import Optional
from datetime import datetime
import uuid


class AgentResponse(BaseModel):
    id: uuid.UUID
    name: str
    agent_type: str
    description: Optional[str] = None
    status: str
    model: str
    capabilities: Optional[list] = None
    is_active: bool
    total_tasks: int
    successful_tasks: int
    failed_tasks: int
    avg_response_time: Optional[float] = None
    last_active_at: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True


class AgentMessage(BaseModel):
    from_agent: str
    to_agent: str
    message_type: str
    content: str
    goal_id: Optional[uuid.UUID] = None
    task_id: Optional[uuid.UUID] = None
    metadata: Optional[dict] = None


class AgentTaskAssign(BaseModel):
    goal_id: uuid.UUID
    task_description: str
    assigned_agent: str
    context: Optional[dict] = None
