"""
Business logic for task CRUD, searching/filtering/sorting/pagination,
and dashboard statistics.
"""
from datetime import datetime, timezone

from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.models.task import Task, TaskCategory, TaskPriority, TaskStatus
from app.schemas.task import DashboardStats, TaskCreate, TaskUpdate

ALLOWED_SORT_FIELDS = {
    "created_at": Task.created_at,
    "deadline": Task.deadline,
    "priority": Task.priority,
    "title": Task.title,
}


def _attach_overdue_flag(task: Task) -> Task:
    """Set a transient `is_overdue` attribute for API responses."""
    now = datetime.now(timezone.utc)
    deadline = task.deadline
    is_overdue = bool(
        deadline
        and task.status == TaskStatus.PENDING
        and (deadline.replace(tzinfo=timezone.utc) if deadline.tzinfo is None else deadline) < now
    )
    task.is_overdue = is_overdue
    return task


def create_task(db: Session, owner_id: int, task_in: TaskCreate) -> Task:
    task = Task(owner_id=owner_id, **task_in.model_dump())
    db.add(task)
    db.commit()
    db.refresh(task)
    return _attach_overdue_flag(task)


def get_task_or_404(db: Session, owner_id: int, task_id: int) -> Task:
    task = (
        db.query(Task).filter(Task.id == task_id, Task.owner_id == owner_id).first()
    )
    if not task:
        raise NotFoundError(f"Task with id {task_id} not found")
    return _attach_overdue_flag(task)


def update_task(db: Session, owner_id: int, task_id: int, task_in: TaskUpdate) -> Task:
    task = db.query(Task).filter(Task.id == task_id, Task.owner_id == owner_id).first()
    if not task:
        raise NotFoundError(f"Task with id {task_id} not found")

    update_data = task_in.model_dump(exclude_unset=True)

    # If status is transitioning to completed, stamp completed_at.
    if update_data.get("status") == TaskStatus.COMPLETED and task.status != TaskStatus.COMPLETED:
        task.completed_at = datetime.now(timezone.utc)
    elif update_data.get("status") == TaskStatus.PENDING:
        task.completed_at = None

    for field, value in update_data.items():
        setattr(task, field, value)

    db.commit()
    db.refresh(task)
    return _attach_overdue_flag(task)


def delete_task(db: Session, owner_id: int, task_id: int) -> None:
    task = db.query(Task).filter(Task.id == task_id, Task.owner_id == owner_id).first()
    if not task:
        raise NotFoundError(f"Task with id {task_id} not found")
    db.delete(task)
    db.commit()


def mark_task_completed(db: Session, owner_id: int, task_id: int) -> Task:
    task = db.query(Task).filter(Task.id == task_id, Task.owner_id == owner_id).first()
    if not task:
        raise NotFoundError(f"Task with id {task_id} not found")

    task.status = TaskStatus.COMPLETED
    task.completed_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(task)
    return _attach_overdue_flag(task)


def list_tasks(
    db: Session,
    owner_id: int,
    *,
    search: str | None = None,
    category: TaskCategory | None = None,
    priority: TaskPriority | None = None,
    status: TaskStatus | None = None,
    sort_by: str = "created_at",
    sort_order: str = "desc",
    page: int = 1,
    page_size: int = 10,
) -> tuple[list[Task], int]:
    query = db.query(Task).filter(Task.owner_id == owner_id)

    if search:
        like_pattern = f"%{search}%"
        query = query.filter(
            or_(Task.title.ilike(like_pattern), Task.description.ilike(like_pattern))
        )

    if category:
        query = query.filter(Task.category == category)
    if priority:
        query = query.filter(Task.priority == priority)
    if status:
        query = query.filter(Task.status == status)

    total = query.count()

    sort_column = ALLOWED_SORT_FIELDS.get(sort_by, Task.created_at)
    sort_column = sort_column.desc() if sort_order == "desc" else sort_column.asc()
    query = query.order_by(sort_column)

    offset = (page - 1) * page_size
    tasks = query.offset(offset).limit(page_size).all()
    tasks = [_attach_overdue_flag(t) for t in tasks]

    return tasks, total


def get_dashboard_stats(db: Session, owner_id: int) -> DashboardStats:
    base_query = db.query(Task).filter(Task.owner_id == owner_id)

    total = base_query.count()
    completed = base_query.filter(Task.status == TaskStatus.COMPLETED).count()
    pending = base_query.filter(Task.status == TaskStatus.PENDING).count()
    high_priority = base_query.filter(Task.priority == TaskPriority.HIGH).count()

    now = datetime.now(timezone.utc)
    overdue = (
        base_query.filter(Task.status == TaskStatus.PENDING)
        .filter(Task.deadline.isnot(None))
        .filter(Task.deadline < now)
        .count()
    )

    completion_rate = round((completed / total) * 100, 2) if total else 0.0

    return DashboardStats(
        total_tasks=total,
        completed_tasks=completed,
        pending_tasks=pending,
        overdue_tasks=overdue,
        high_priority_tasks=high_priority,
        completion_rate=completion_rate,
    )
