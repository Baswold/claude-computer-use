# Claude Automation Orchestrator API

This FastAPI backend exposes a production-ready API for orchestrating Claude-powered automation workflows. It manages projects, workflows, step definitions, and run telemetry while providing dashboard metrics for monitoring automation health.

## Features

- CRUD endpoints for projects and workflows with SQLite persistence via SQLAlchemy 2.0.
- Automation run management with event logging to capture progress at each step.
- Dashboard metrics summarizing recent activity and success trends.
- Automatic seeding of demo data so the companion frontend has rich content out of the box.
- CORS enabled for local development with the React frontend.

## Getting started

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

The API will be available at `http://127.0.0.1:8000`. Visit `/docs` for interactive OpenAPI documentation.

## Running tests

```bash
pytest
```

The test suite uses FastAPI's `TestClient` to validate key endpoints and data flows.
