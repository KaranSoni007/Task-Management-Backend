# Task Management API

An asynchronous RESTful Task Management API built with **FastAPI**, **SQLAlchemy (Async)**, **PostgreSQL**, **Alembic**, and **JWT Authentication**.

---

## Features

- **User Authentication & Security**
  - User registration (`/users/signup`) with email uniqueness checks
  - Argon2 password hashing via `pwdlib[argon2]`
  - OAuth2 Password Flow login (`/users/login`) issuing HS256-signed JWT access tokens (30-minute expiration)
  - Protected routes using `OAuth2PasswordBearer` and `get_current_user` dependency
  - Active-user enforcement (`is_active` check returning `403 Forbidden` for inactive accounts)
- **User-Scoped Task Management**
  - Full CRUD operations on tasks (`/tasks`)
  - All task endpoints are authenticated and strictly scoped to the logged-in user (`Task.user_id == current_user.user_id`)
  - Supports partial updates (`PATCH`), full replacement (`PUT`), individual deletion, and bulk deletion of the current user's tasks
- **Async Database & Migrations**
  - Async PostgreSQL connectivity via `SQLAlchemy[asyncio]` and `asyncpg`
  - Schema versioning and migrations managed with **Alembic**

---

## Tech Stack

- **Framework:** FastAPI
- **Server:** Uvicorn
- **Database & ORM:** PostgreSQL, SQLAlchemy (Async), `asyncpg`
- **Migrations:** Alembic
- **Auth & Hashing:** PyJWT, `pwdlib[argon2]`, `python-multipart`
- **Validation & Config:** Pydantic v2 (`pydantic[email]`), `python-dotenv`
- **Package Manager:** `uv` (Python `>=3.14`)

---

## Project Structure

```text
Task Management/
├── alembic/                 # Alembic migration environment and version scripts
├── app/
│   ├── core/
│   │   └── security.py      # Password hashing, JWT creation, and get_current_user dependency
│   ├── db/
│   │   ├── base.py          # SQLAlchemy declarative Base
│   │   └── database.py      # Async engine, session factory, get_db, and test_db
│   ├── models/
│   │   ├── tasks.py         # Task SQLAlchemy model
│   │   └── users.py         # User SQLAlchemy model
│   ├── routers/
│   │   ├── tasks.py         # /tasks CRUD routes
│   │   └── users.py         # /users signup, login, and profile routes
│   └── schemas/
│       ├── tasks.py         # Pydantic schemas for tasks
│       └── users.py         # Pydantic schemas for users and tokens
├── alembic.ini              # Alembic configuration
├── main.py                  # FastAPI application entrypoint
├── pyproject.toml           # Project metadata and dependencies
└── uv.lock                  # Locked dependency versions
```

---

## Getting Started

### 1. Prerequisites

- Python `>= 3.14`
- PostgreSQL database instance
- [`uv`](https://docs.astral.sh/uv/) (recommended) or `pip`

### 2. Install Dependencies

Using `uv`:

```bash
uv sync
```

### 3. Environment Variables

Create a `.env` file in the project root with the following variables:

```env
DATABASE_URL=postgresql+asyncpg://<user>:<password>@<host>:<port>/<database>
JWT_SECRET_KEY=<your-secret-key>
```

### 4. Run Database Migrations

Apply the Alembic migrations to create the `users` and `tasks` tables:

```bash
uv run alembic upgrade head
```

### 5. Start the Development Server

```bash
uv run uvicorn main:app --reload
```

Once running, open the interactive API documentation at:
- **Swagger UI:** `http://127.0.0.1:8000/docs`
- **ReDoc:** `http://127.0.0.1:8000/redoc`

---

## API Endpoints

### Health Check

| Method | Endpoint | Auth | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/` | No | Verifies database connectivity (`SELECT 1`) |

### Users (`/users`)

| Method | Endpoint | Auth | Description |
| :--- | :--- | :--- | :--- |
| `POST` | `/users/signup` | No | Register a new user account |
| `POST` | `/users/login` | No | Authenticate via OAuth2 form (`username` = email) and receive a JWT |
| `GET` | `/users/me` | Yes | Get the currently authenticated user's profile |

### Tasks (`/tasks`)

All `/tasks` endpoints require a valid `Authorization: Bearer <token>` header and operate only on tasks owned by the authenticated user.

| Method | Endpoint | Auth | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/tasks` | Yes | List all tasks for the current user (newest first) |
| `POST` | `/tasks` | Yes | Create a new task |
| `GET` | `/tasks/{task_id}` | Yes | Get a single task by ID |
| `PUT` | `/tasks/{task_id}` | Yes | Replace a task's title, description, and completion status |
| `PATCH` | `/tasks/{task_id}` | Yes | Partially update a task |
| `DELETE` | `/tasks/{task_id}` | Yes | Delete a single task by ID |
| `DELETE` | `/tasks` | Yes | Delete all tasks belonging to the current user |

---

## Authentication & Authorization Overview

1. **Authentication:** `/users/login` verifies the user's email and Argon2-hashed password, then returns a JWT containing `sub` (the user's ID) and `exp` (30 minutes).
2. **Request Verification:** Protected endpoints depend on `get_current_user`, which extracts the Bearer token via `OAuth2PasswordBearer`, decodes the JWT using `JWT_SECRET_KEY` (`HS256`), loads the `User` from PostgreSQL, and verifies `user.is_active`.
3. **Authorization (Ownership):** Every `/tasks` query filters by `Task.user_id == current_user.user_id`, ensuring users can only view, modify, or delete their own tasks.
