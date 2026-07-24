"""
Seed the database with a demo user and a handful of sample tasks.

Usage:
    python seed.py
"""
from datetime import datetime, timedelta, timezone

from app.core.security import hash_password
from app.database.database import Base, SessionLocal, engine
from app.models.task import Task, TaskCategory, TaskPriority, TaskStatus
from app.models.user import User

DEMO_EMAIL = "demo@student.com"
DEMO_PASSWORD = "Demo@1234"


def seed() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    try:
        existing = db.query(User).filter(User.email == DEMO_EMAIL).first()
        if existing:
            print(f"Demo user already exists: {DEMO_EMAIL}")
            return

        user = User(
            full_name="Demo Student",
            email=DEMO_EMAIL,
            hashed_password=hash_password(DEMO_PASSWORD),
        )
        db.add(user)
        db.commit()
        db.refresh(user)

        now = datetime.now(timezone.utc)

        sample_tasks = [
            Task(
                owner_id=user.id,
                title="Finish DBMS assignment",
                description="Complete ER diagram and normalization exercises for Unit 3.",
                category=TaskCategory.ASSIGNMENT,
                priority=TaskPriority.HIGH,
                status=TaskStatus.PENDING,
                deadline=now + timedelta(days=2),
            ),
            Task(
                owner_id=user.id,
                title="Revise ML clustering notes",
                description="Go through K-Means and hierarchical clustering before the quiz.",
                category=TaskCategory.REVISION,
                priority=TaskPriority.MEDIUM,
                status=TaskStatus.PENDING,
                deadline=now + timedelta(days=5),
            ),
            Task(
                owner_id=user.id,
                title="Submit mini project report",
                description="Fish biomass estimation literature review draft.",
                category=TaskCategory.PROJECT,
                priority=TaskPriority.HIGH,
                status=TaskStatus.COMPLETED,
                deadline=now - timedelta(days=1),
                completed_at=now - timedelta(hours=5),
            ),
            Task(
                owner_id=user.id,
                title="Prepare for GATE mock test",
                description="Attempt a full-length mock and review weak topics.",
                category=TaskCategory.EXAM,
                priority=TaskPriority.MEDIUM,
                status=TaskStatus.PENDING,
                deadline=now - timedelta(days=1),  # intentionally overdue
            ),
            Task(
                owner_id=user.id,
                title="Organize study desk",
                description="Quick personal task, low priority.",
                category=TaskCategory.PERSONAL,
                priority=TaskPriority.LOW,
                status=TaskStatus.PENDING,
                deadline=None,
            ),
        ]

        db.add_all(sample_tasks)
        db.commit()

        print("Seed complete.")
        print(f"  Demo login -> email: {DEMO_EMAIL}  password: {DEMO_PASSWORD}")
        print(f"  Created {len(sample_tasks)} sample tasks.")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
