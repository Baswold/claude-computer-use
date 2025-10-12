from __future__ import annotations

import os
from pathlib import Path
import sys

from fastapi.testclient import TestClient

BASE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE_DIR))

TEST_DB = Path(__file__).parent / "test.db"
if TEST_DB.exists():
    TEST_DB.unlink()

os.environ["ORCHESTRATOR_DB_URL"] = f"sqlite:///{TEST_DB}"
os.environ["ORCHESTRATOR_SKIP_SEED"] = "1"

from app.database import Base, engine  # noqa: E402
from app.main import app  # noqa: E402

Base.metadata.drop_all(bind=engine)
Base.metadata.create_all(bind=engine)

client = TestClient(app)


def test_project_workflow_lifecycle():
    project_payload = {
        "name": "Automation QA",
        "description": "Validate nightly regression flows",
        "owner": "qa@example.com",
        "status": "active",
        "workflows": [
            {
                "name": "Nightly validation",
                "description": "Run smoke tests across staging",
                "trigger": "scheduled",
                "steps": [
                    {
                        "name": "Launch staging",
                        "description": "Open staging portal",
                        "order": 0,
                        "action_type": "browser",
                        "config": {"url": "https://staging.example.com"},
                    }
                ],
            }
        ],
    }

    response = client.post("/projects", json=project_payload)
    assert response.status_code == 201
    project = response.json()
    workflow_id = project["workflows"][0]["id"]

    run_payload = {"triggered_by": "scheduler", "notes": "Nightly run"}
    run_response = client.post(f"/runs/workflows/{workflow_id}", json=run_payload)
    assert run_response.status_code == 201
    run = run_response.json()
    assert run["status"] == "pending"

    update_response = client.patch(f"/runs/{run['id']}", json={"status": "completed"})
    assert update_response.status_code == 200
    updated = update_response.json()
    assert updated["status"] == "completed"
    assert updated["events"][-1]["status"] == "completed"


def test_dashboard_metrics_updates_after_run():
    metrics_response = client.get("/dashboard/metrics")
    assert metrics_response.status_code == 200
    metrics = metrics_response.json()
    assert metrics["total_projects"] >= 1
    assert metrics["active_workflows"] >= 1
    assert metrics["success_rate"] >= 0
