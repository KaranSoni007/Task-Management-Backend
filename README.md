# Task Management API

A backend Task Management REST API built with **FastAPI**, **Async SQLAlchemy**, **PostgreSQL**, **Alembic**, **PyJWT**, and **Argon2 (`pwdlib`)**.

---

## Tech Stack

- **Framework:** FastAPI
- **Database & ORM:** PostgreSQL (`asyncpg`) + SQLAlchemy (asyncio)
- **Migrations:** Alembic
- **Authentication:** OAuth2 Bearer JWT (`pyjwt`, `HS256`)
- **Password Hashing:** Argon2 (`pwdlib[argon2]`)
- **Validation:** Pydantic v2

---

## Project Structure

```text
app/
├── core/security.py        # Password hashing, JWT creation/decoding, auth & RBAC dependencies
├── db/database.py          # Async engine, session factory, get_db dependency
├── models/                 # SQLAlchemy ORM models (User, Task)
├── routers/                # FastAPI route handlers (users, admin, tasks)
├── schemas/                # Pydantic request/response schemas
└── services/               # Database & business logic
alembic/                    # Database migrations
scripts/seed_superadmin.py  # CLI script to seed the initial superadmin account
main.py                     # FastAPI application entrypoint
```

---

## Authentication & RBAC

### 1. Roles & Approval Status

Every user in the `users` table has:
- **`user_role`**: `"user"`, `"admin"`, or `"superadmin"`
- **`approval_status`**: `"pending"`, `"approved"`, or `"rejected"`
- **`is_active`**: boolean (`True` by default)

| Role | How Created | Initial Status | Capabilities |
| :--- | :--- | :--- | :--- |
| **`user`** | `POST /users/signup` | `approved` | Manage their own tasks (`/tasks`) and view their profile (`/users/me`) |
| **`admin`** | `POST /users/admin-signup` | `pending` | Cannot log in until approved by a `superadmin` |
| **`superadmin`** | `scripts/seed_superadmin.py` | `approved` | View and approve/reject pending admin requests (`/admin/requests`) |

### 2. Password Hashing & Login Flow

- Passwords are hashed using **Argon2** via `pwdlib.PasswordHash.recommended()`.
- `POST /users/login` accepts standard OAuth2 form data (`username` = email, `password`).
- Emails are normalized (`strip().lower()`) for case-insensitive lookups.
- Login succeeds **only** if:
  1. Email and password match (`401 Unauthorized` otherwise).
  2. `user.is_active` is `True` (`403 Forbidden` otherwise).
  3. `user.approval_status == "approved"` (`403 Forbidden` otherwise).
- On success, the server returns a signed **JWT access token** (`HS256`, valid for **30 minutes**) containing `sub` (`user_id`) and `exp`.

### 3. Request Authorization (`get_current_user` & RBAC)

- **`get_current_user`** ([app/core/security.py](app/core/security.py)):
  - Extracts the `Bearer` token, verifies the JWT signature and expiration, and loads the user from PostgreSQL.
  - Re-checks `user.is_active` and `user.approval_status == "approved"` on **every request** so deactivated or unapproved users cannot continue using old tokens.
- **`require_superadmin`** ([app/core/security.py](app/core/security.py)):
  - Ensures `current_user.user_role == "superadmin"`, otherwise returns `403 Forbidden`.
  - Protects `GET /admin/requests` and `PUT /admin/requests/{user_id}`.
- **`require_admin`** ([app/core/security.py](app/core/security.py)):
  - Reusable dependency allowing `"admin"` and `"superadmin"` roles.
- **Task Ownership** ([app/routers/task_routers.py](app/routers/task_routers.py)):
  - All `/tasks` routes require `get_current_user` and filter queries by `Task.user_id == current_user.user_id`, so users can only view, update, or delete their own tasks.

---

## Setup & Running Locally

### 1. Configure `.env`

Create a `.env` file in the project root:

```env
DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/task_management
JWT_SECRET_KEY=your-secret-key
SUPERADMIN_NAME=Super Admin
SUPERADMIN_EMAIL=superadmin@example.com
SUPERADMIN_PASSWORD=your-strong-password
```

### 2. Install Dependencies

```bash
uv sync
```

### 3. Run Database Migrations

```bash
uv run alembic upgrade head
```

### 4. Seed the Superadmin Account

```bash
uv run python -m scripts.seed_superadmin
```

### 5. Start the Server

```bash
uv run uvicorn main:app --reload
```

Interactive API docs will be available at `http://127.0.0.1:8000/docs`.

---

## API Endpoints

### Users & Auth (`/users`)
- `POST /users/signup` — Register a regular user (`approved` immediately)
- `POST /users/admin-signup` — Request an admin account (`pending` approval)
- `POST /users/login` — Authenticate and receive a JWT bearer token
- `GET /users/me` — Get the currently authenticated user's profile

### Admin Management (`/admin`) — *Superadmin only*
- `GET /admin/requests` — List all pending admin signup requests
- `PUT /admin/requests/{user_id}` — Approve or reject a pending admin (`{"approval_status": "approved" | "rejected"}`)

### Tasks (`/tasks`) — *Authenticated user*
- `GET /tasks` — List all tasks owned by the current user
- `POST /tasks` — Create a new task
- `GET /tasks/{task_id}` — Get a specific task owned by the current user
- `PUT /tasks/{task_id}` — Update a task owned by the current user
- `DELETE /tasks/{task_id}` — Delete a task owned by the current user
- `DELETE /tasks` — Delete all tasks owned by the current user
