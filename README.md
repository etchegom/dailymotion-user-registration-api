# dailymotion-user-registration-api

A FastAPI-based user registration API that handles account creation and email-based activation with a time-limited verification code.

> Full specification: [docs/user_registration_api.md](docs/user_registration_api.md)

---

## Table of Contents

- [Architecture](#architecture)
- [Tech Stack](#tech-stack)
- [Prerequisites](#prerequisites)
- [Getting Started](#getting-started)
- [Environment Variables](#environment-variables)
- [API Endpoints](#api-endpoints)
- [Running Tests](#running-tests)
- [Project Structure](#project-structure)

---

## Architecture

```
┌──────────┐        ┌──────────────────────────────────┐        ┌────────────────┐
│  Client  │──────▶ │       FastAPI Application        │──────▶ │  PostgreSQL 16 │
└──────────┘        │                                  │        └────────────────┘
                    │  • GET  /api/health/             │
                    │  • POST /api/users/              │        ┌────────────────┐
                    │  • POST /api/users/activate      │──────▶ │  Mock Mailer   │
                    │  • POST /api/users/resend-       │        │  (HTTP API)    │
                    │         activation-code          │        └────────────────┘
                    └──────────────────────────────────┘
```

On startup the app connects to PostgreSQL via an `asyncpg` connection pool and runs schema migrations automatically (lifespan event). The email service is treated as a third-party HTTP API and is provided as a mock mailer container.

User creation and email dispatch are wrapped in an `asyncpg` transaction: if the email call fails the user row is rolled back.

---

## Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3.12 |
| Framework | FastAPI |
| Database | PostgreSQL 16 (via `asyncpg`) |
| Validation | Pydantic v2 / pydantic-settings |
| Server | Uvicorn |
| Containers | Docker / Docker Compose |
| Testing | pytest / pytest-asyncio / httpx / respx |
| Linting / Formatting | Ruff |

---

## Prerequisites

- [Docker](https://docs.docker.com/get-docker/) and [Docker Compose](https://docs.docker.com/compose/install/)

No other dependency needs to be installed locally to run the stack.

---

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/your-username/dailymotion-user-registration-api.git
cd dailymotion-user-registration-api
```

### 2. Configure environment variables

```bash
cp .env.example .env
```

Edit `.env` if you need to override the default values (see [Environment Variables](#environment-variables)).

### 3. Build and start the stack

```bash
make start
# or: docker compose up --build
```

The API will be available at **http://localhost:8000**.
The interactive docs (Swagger UI) are at **http://localhost:8000/docs**.
The mock mailer UI is at **http://localhost:8001**.

### 4. Stop the stack

```bash
make stop
# or: docker compose down
```

To also remove the database volume:

```bash
docker compose down -v
```

---

## Environment Variables

| Variable | Default | Description |
|---|---|---|
| `POSTGRES_USER` | `postgres` | PostgreSQL username |
| `POSTGRES_PASSWORD` | `password` | PostgreSQL password |
| `POSTGRES_DB` | `dailymotion_user_registration` | Database name |
| `POSTGRES_HOST` | `localhost` | Database host (`db` inside Docker) |
| `POSTGRES_PORT` | `5432` | PostgreSQL port |
| `EMAIL_API_URL` | *(required)* | URL of the email HTTP API (`http://mailer:8001/send` in Docker) |
| `EMAIL_API_TIMEOUT_SECONDS` | `5` | Timeout for email API calls |
| `CODE_TTL_SECONDS` | `60` | Time to live of an activation code, in seconds |

---

## API Endpoints

Interactive documentation is available at `/docs` (Swagger UI).

---

## Running Tests

Tests use ASGI transport and do **not** require the Docker stack to be running. External HTTP calls (email gateway) are mocked with `respx`.

```bash
make test
# or: uv run pytest tests/ -v
```

---

## Project Structure

```
.
├── app/
│   ├── main.py              # FastAPI app factory & lifespan
│   ├── settings.py          # Pydantic-settings configuration
│   ├── dependencies.py      # FastAPI dependency providers
│   ├── security.py          # Password hashing & activation code generation
│   ├── exceptions.py        # Domain exceptions
│   ├── db/
│   │   ├── migrations.py    # Schema migrations (run on startup)
│   │   └── pool.py          # asyncpg connection pool wrapper
│   ├── routers/
│   │   ├── health.py        # GET /api/health/
│   │   └── registration.py  # POST /api/users/*
│   ├── schemas/
│   │   └── registration.py  # Pydantic request/response models
│   └── services/
│       ├── email_gateway.py      # HTTP client for the email API
│       ├── models.py             # Domain models
│       ├── registration_service.py # Business logic
│       └── user_repository.py    # Data access layer (raw SQL)
├── tests/
│   ├── conftest.py          # Shared fixtures (async client)
│   └── routers/
│       ├── test_health.py
│       ├── test_registration.py
│       └── test_security.py
├── docs/
│   └── user_registration_api.md  # Original specification
├── docker-compose.yml
├── Dockerfile
├── pyproject.toml
├── requirements.txt         # Locked dependencies (generated by uv)
└── .env.example
```

## TODO next
- Complete CI deployment and make a first release (push tag)
- Improve logs and plug Sentry
