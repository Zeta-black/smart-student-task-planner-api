"""
Pydantic schemas for task CRUD, filtering, pagination, and dashboard stats.
"""
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.task import TaskCategory, TaskPriority, TaskStatus


class TaskCreate(BaseModel):
    title: str = Field(min_length=2, max_length=200)
    description: str | None = Field(default=None, max_length=2000)
    category: TaskCategory = TaskCategory.PERSONAL
    priority: TaskPriority = TaskPriority.MEDIUM
    deadline: datetime | None = None


class TaskUpdate(BaseModel):
    """All fields optional so callers can send a partial update."""

    title: str | None = Field(default=None, min_length=2, max_length=200)
    description: str | None = Field(default=None, max_length=2000)
    category: TaskCategory | None = None
    priority: TaskPriority | None = None
    status: TaskStatus | None = None
    deadline: datetime | None = None


class TaskResponse(BaseModel):
    id: int
    title: str
    description: str | None
    category: TaskCategory
    priority: TaskPriority
    status: TaskStatus
    deadline: datetime | None
    created_at: datetime
    updated_at: datetime
    completed_at: datetime | None
    is_overdue: bool = False

    model_config = ConfigDict(from_attributes=True)


class PaginatedTasks(BaseModel):
    total: int
    page: int
    page_size: int
    total_pages: int
    items: list[TaskResponse]


class DashboardStats(BaseModel):
    total_tasks: int
    completed_tasks: int
    pending_tasks: int
    overdue_tasks: int
    high_priority_tasks: int
    completion_rate: float
