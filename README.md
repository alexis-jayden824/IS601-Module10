# Module 10 IS601 Project

## Overview
This project is a FastAPI + SQLAlchemy calculator application that now includes a complete user model workflow:

- SQLAlchemy user model with unique `username` and `email`
- `password_hash` storage with secure hashing helpers
- `created_at` timestamps
- Pydantic schemas for create/read operations
- Unit and integration tests (including PostgreSQL-backed tests in CI)
- CI/CD workflow that runs tests and publishes a Docker image to Docker Hub on successful builds from `main`

## Run Locally

### 1. Create and activate a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Run tests locally

```bash
pytest --disable-warnings -q
```

### 4. Optional: run PostgreSQL integration tests locally

Start PostgreSQL (for example with Docker Compose), then run:

```bash
export DATABASE_URL=postgresql://postgres:postgres@localhost:5432/fastapi_test_db
export RUN_POSTGRES_TESTS=1
pytest tests/integration/test_user_postgres.py -q
```

## Working with PostgreSQL and pgAdmin

- PostgreSQL and pgAdmin are configured in [docker-compose.yml](docker-compose.yml).
- Use pgAdmin for inspecting schemas/tables and validating SQL data.
- Application-side SQLAlchemy model and schema logic is implemented in:
   - [app/models/user.py](app/models/user.py)
   - [app/schemas/user.py](app/schemas/user.py)

## CI/CD

The GitHub Actions workflow is in [.github/workflows/test.yml](.github/workflows/test.yml).

- Test job:
   - Starts a PostgreSQL service container
   - Sets `RUN_POSTGRES_TESTS=1`
   - Runs the full pytest suite
- Deploy job:
   - Runs only after tests pass
   - Logs into Docker Hub using repository secrets
   - Pushes Docker image tags:
      - `DOCKERHUB_USERNAME/module10_is601:latest`
      - `DOCKERHUB_USERNAME/module10_is601:<commit-sha>`

Required repository secrets:

- `DOCKERHUB_USERNAME`
- `DOCKERHUB_TOKEN`

## Docker Hub Repository

- Docker Hub image link: https://hub.docker.com/r/DOCKERHUB_USERNAME/module10_is601

Replace `DOCKERHUB_USERNAME` with your actual Docker Hub username in your final submission.

## Submission Checklist

- Push this repository to your own GitHub account.
- Confirm tests pass locally and in GitHub Actions.
- Confirm image is pushed to Docker Hub from `main`.
- Include your GitHub repository URL and your Docker Hub image URL in your course submission.
