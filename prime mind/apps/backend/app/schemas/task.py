from pydantic import BaseModel
from typing import Optional
from datetime import datetime
import uuid


class TaskCreate(BaseModel):
    goal_id: uuid.UUID
    title: str
    description: Optional[str] = None
    task_type: str = "execution"
    assigned_agent: Optional[str] = None
    priority: int = 0
    dependencies: Optional[list] = None


class TaskResponse(BaseModel):
    id: uuid.UUID
    goal_id: uuid.UUID
    parent_task_id: Optional[uuid.UUID] = None
    assigned_agent: Optional[str] = None
    title: str
    description: Optional[str] = None
    task_type: str
    status: str
    priority: int
    progress: float
    input_data: Optional[str] = None
    output_data: Optional[str] = None
    execution_order: int
    dependencies: Optional[list] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True


class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None
    progress: Optional[float] = None
    output_data: Optional[str] = None
    assigned_agent: Optional[str] = None
