"""
Task endpoints: CRUD, search/filter/sort/pagination, mark-complete,
and dashboard statistics.
"""
import math

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user
from app.database.database import get_db
from app.models.task import TaskCategory, TaskPriority, TaskStatus
from app.models.user import User
from app.schemas.task import (
    DashboardStats,
    PaginatedTasks,
    TaskCreate,
    TaskResponse,
    TaskUpdate,
)
from app.services import task_service

router = APIRouter(prefix="/api/v1/tasks", tags=["Tasks"])


@router.post("", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
def create_task(
    task_in: TaskCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create a new task belonging to the current user."""
    return task_service.create_task(db, current_user.id, task_in)


@router.get("", response_model=PaginatedTasks)
def list_tasks(
    search: str | None = Query(default=None, description="Search title/description"),
    category: TaskCategory | None = Query(default=None),
    priority: TaskPriority | None = Query(default=None),
    status_: TaskStatus | None = Query(default=None, alias="status"),
    sort_by: str = Query(default="created_at", pattern="^(created_at|deadline|priority|title)$"),
    sort_order: str = Query(default="desc", pattern="^(asc|desc)$"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List the current user's tasks with search, filtering, sorting and pagination."""
    tasks, total = task_service.list_tasks(
        db,
        current_user.id,
        search=search,
        category=category,
        priority=priority,
        status=status_,
        sort_by=sort_by,
        sort_order=sort_order,
        page=page,
        page_size=page_size,
    )
    total_pages = math.ceil(total / page_size) if total else 0
    return PaginatedTasks(
        total=total, page=page, page_size=page_size, total_pages=total_pages, items=tasks
    )


@router.get("/dashboard", response_model=DashboardStats)
def dashboard(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Return aggregate statistics for the current user's tasks."""
    return task_service.get_dashboard_stats(db, current_user.id)


@router.get("/{task_id}", response_model=TaskResponse)
def get_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return task_service.get_task_or_404(db, current_user.id, task_id)


@router.put("/{task_id}", response_model=TaskResponse)
def update_task(
    task_id: int,
    task_in: TaskUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Partially update a task (title, description, category, priority, status, deadline)."""
    return task_service.update_task(db, current_user.id, task_id, task_in)


@router.patch("/{task_id}/complete", response_model=TaskResponse)
def complete_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Convenience endpoint to mark a task as completed."""
    return task_service.mark_task_completed(db, current_user.id, task_id)


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    task_service.delete_task(db, current_user.id, task_id)
    return None
