# 📚 Smart Student Task & Study Planner API

A clean, production-style REST API built with **FastAPI** for managing student tasks — assignments, projects, exams, revision, and personal to-dos — with JWT authentication, deadlines, priorities, search/filtering, and a dashboard of progress statistics.

Built as a backend-engineering portfolio project: small enough to fully understand and explain in an interview, but structured the way a real production service would be.

---

## ✨ Overview

Students juggle assignments, project deadlines, exam prep, and revision all at once. This API gives each user a private, authenticated space to create and track study tasks, see what's overdue, and get an at-a-glance dashboard of their progress.

---

## 🚀 Features

**Authentication**
- User registration with email + strong-password validation
- Login with JWT access tokens
- Passwords hashed with bcrypt (via Passlib) — never stored in plain text

**Task Management**
- Full CRUD: create, read, update, delete
- Categories: `assignment`, `project`, `exam`, `revision`, `personal`
- Priorities: `low`, `medium`, `high`
- Status: `pending`, `completed` (with a one-call "mark complete" endpoint)
- Deadlines, with automatic overdue detection

**Discovery**
- Full-text search across title & description
- Filter by category, priority, and status (combinable)
- Sort by `created_at`, `deadline`, `priority`, or `title`
- Pagination with `page` / `page_size`

**Dashboard**
- Total tasks, completed, pending, overdue, and high-priority counts
- Completion rate percentage

**Engineering**
- Layered architecture: routers → services → models (no business logic in routers)
- SQLAlchemy 2.0 models with relationships and Alembic migrations
- Global exception handling with consistent JSON error responses
- CORS, request logging, and request-timing middleware
- Pydantic v2 schemas with real validation (email format, password strength)
- Automatic interactive docs via Swagger UI
- Pytest test suite covering auth and task flows

---

## 🗂️ Folder Structure

```
project/
├── app/
│   ├── api/                 # Route definitions (thin controllers)
│   │   ├── auth.py
│   │   └── tasks.py
│   ├── auth/
│   │   └── dependencies.py  # get_current_user (JWT → User)
│   ├── core/
│   │   ├── security.py      # password hashing + JWT encode/decode
│   │   └── exceptions.py    # custom app-level exceptions
│   ├── database/
│   │   └── database.py      # engine, session, Base, get_db
│   ├── middleware/
│   │   └── logging_middleware.py  # request logging + timing
│   ├── models/
│   │   ├── user.py
│   │   └── task.py
│   ├── schemas/
│   │   ├── user.py
│   │   ├── auth.py
│   │   └── task.py
│   ├── services/
│   │   ├── auth_service.py  # register / login business logic
│   │   └── task_service.py  # CRUD, search, filter, dashboard logic
│   ├── config.py            # settings loaded from .env
│   └── main.py              # FastAPI app, routers, middleware, handlers
├── migrations/               # Alembic migration environment + versions
├── tests/
│   ├── conftest.py           # test DB + TestClient fixtures
│   ├── test_auth.py
│   └── test_tasks.py
├── seed.py                   # creates a demo user + sample tasks
├── run.py                    # `python run.py` starts the dev server
├── requirements.txt
├── alembic.ini
├── .env.example
└── .gitignore
```

---

## 🛠️ Technologies Used

| Layer            | Technology                     |
|------------------|---------------------------------|
| Framework        | FastAPI                        |
| Language         | Python 3.12                    |
| ORM              | SQLAlchemy 2.0                 |
| Database         | SQLite                         |
| Migrations       | Alembic                        |
| Validation       | Pydantic v2                    |
| Auth             | JWT (python-jose) + Passlib (bcrypt) |
| Server           | Uvicorn                        |
| Testing          | Pytest + FastAPI TestClient    |
| Config           | python-dotenv / pydantic-settings |

---

## ⚙️ Installation

```bash
# 1. Clone the repository
git clone <your-repo-url>
cd project

# 2. Create and activate a virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Copy environment variables
cp .env.example .env
```

---

## ▶️ Running Locally

```bash
# 1. Apply database migrations
alembic upgrade head

# 2. (Optional) seed sample data — demo@student.com / Demo@1234
python seed.py

# 3. Start the server
python run.py
# or: uvicorn app.main:app --reload
```

The API will be available at **http://127.0.0.1:8000**

---

## 📖 API Documentation

Interactive Swagger UI (try every endpoint from the browser):
👉 **http://127.0.0.1:8000/docs**

Alternative ReDoc view:
👉 **http://127.0.0.1:8000/redoc**

To call protected endpoints from Swagger, log in via `/api/v1/auth/login`, copy the `access_token`, then click **Authorize** and paste it (no `Bearer` prefix needed — it's added automatically).

---

## 🔍 Example API Requests

### Register
```http
POST /api/v1/auth/register
Content-Type: application/json

{
  "full_name": "Demo Student",
  "email": "demo@student.com",
  "password": "Demo@1234"
}
```

**Response `201`**
```json
{
  "id": 1,
  "full_name": "Demo Student",
  "email": "demo@student.com",
  "created_at": "2026-07-24T07:36:56.000000"
}
```

### Login
```http
POST /api/v1/auth/login
Content-Type: application/json

{
  "email": "demo@student.com",
  "password": "Demo@1234"
}
```

**Response `200`**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### Create a Task
```http
POST /api/v1/tasks
Authorization: Bearer <token>
Content-Type: application/json

{
  "title": "Finish DBMS assignment",
  "description": "Complete ER diagram for Unit 3",
  "category": "assignment",
  "priority": "high",
  "deadline": "2026-07-30T18:00:00"
}
```

### Search + Filter + Paginate
```http
GET /api/v1/tasks?search=assignment&category=assignment&priority=high&sort_by=deadline&sort_order=asc&page=1&page_size=10
Authorization: Bearer <token>
```

**Response `200`**
```json
{
  "total": 1,
  "page": 1,
  "page_size": 10,
  "total_pages": 1,
  "items": [
    {
      "id": 1,
      "title": "Finish DBMS assignment",
      "category": "assignment",
      "priority": "high",
      "status": "pending",
      "deadline": "2026-07-30T18:00:00",
      "is_overdue": false
    }
  ]
}
```

### Dashboard Stats
```http
GET /api/v1/tasks/dashboard
Authorization: Bearer <token>
```

**Response `200`**
```json
{
  "total_tasks": 5,
  "completed_tasks": 1,
  "pending_tasks": 4,
  "overdue_tasks": 1,
  "high_priority_tasks": 2,
  "completion_rate": 20.0
}
```

---

## 🧪 Running Tests

```bash
pytest tests/ -v
```

Tests run against an isolated SQLite file (`test.db`), independent of your development database, and cover registration, login, validation errors, JWT protection, task CRUD, search/filter, pagination, and dashboard stats.

---

## 📸 Screenshots

*(Add screenshots of Swagger UI and example responses here before sharing the repo.)*

---

## 🔮 Future Improvements

- Refresh tokens + token revocation/blacklisting
- Role-based access (e.g. mentor/admin view of a student's tasks)
- Recurring tasks and study-session reminders
- PostgreSQL support for production deployment
- Rate limiting on auth endpoints
- Docker + docker-compose setup for one-command startup

---

## 👤 Author

Built by **Thakar** — [Portfolio](https://zeta-black.netlify.app) · [GitHub](https://github.com/Zeta-black) · [LinkedIn](https://linkedin.com/in/thakarshianand)
