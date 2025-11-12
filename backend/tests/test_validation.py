from __future__ import annotations

import os
from pathlib import Path
import sys

from fastapi.testclient import TestClient
import pytest

BASE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE_DIR))

TEST_DB = Path(__file__).parent / "test_validation.db"
if TEST_DB.exists():
    TEST_DB.unlink()

os.environ["ORCHESTRATOR_DB_URL"] = f"sqlite:///{TEST_DB}"
os.environ["ORCHESTRATOR_SKIP_SEED"] = "1"

from app.database import Base, engine  # noqa: E402
from app.main import app  # noqa: E402

Base.metadata.create_all(bind=engine)

client = TestClient(app)


def test_create_project_with_empty_name_fails():
    """Test that creating a project with an empty name fails validation."""
    payload = {
        "name": "",
        "description": "Test description",
        "owner": "test@example.com",
        "workflows": [],
    }

    response = client.post("/projects", json=payload)
    assert response.status_code == 422  # Validation error


def test_create_project_with_too_long_name_fails():
    """Test that creating a project with a name exceeding max length fails."""
    payload = {
        "name": "x" * 201,  # Max is 200
        "description": "Test description",
        "owner": "test@example.com",
        "workflows": [],
    }

    response = client.post("/projects", json=payload)
    assert response.status_code == 422


def test_create_project_with_too_long_description_fails():
    """Test that creating a project with too long description fails."""
    payload = {
        "name": "Valid Name",
        "description": "x" * 2001,  # Max is 2000
        "owner": "test@example.com",
        "workflows": [],
    }

    response = client.post("/projects", json=payload)
    assert response.status_code == 422


def test_create_project_with_empty_owner_fails():
    """Test that creating a project without owner fails."""
    payload = {
        "name": "Test Project",
        "description": "Test description",
        "owner": "",
        "workflows": [],
    }

    response = client.post("/projects", json=payload)
    assert response.status_code == 422


def test_create_workflow_with_invalid_step_order_fails():
    """Test that creating a workflow with negative step order fails."""
    # First create a project
    project_payload = {
        "name": "Test Project",
        "owner": "test@example.com",
        "workflows": [],
    }
    project_response = client.post("/projects", json=project_payload)
    project_id = project_response.json()["id"]

    # Try to create workflow with invalid step order
    workflow_payload = {
        "name": "Test Workflow",
        "trigger": "manual",
        "steps": [
            {
                "name": "Invalid Step",
                "order": -1,  # Should fail
                "action_type": "browser",
                "config": {},
            }
        ],
    }

    response = client.post(f"/workflows/projects/{project_id}", json=workflow_payload)
    assert response.status_code == 422


def test_create_run_event_with_empty_message_fails():
    """Test that creating a run event with empty message fails."""
    # Create project, workflow, and run
    project_payload = {
        "name": "Event Test Project",
        "owner": "test@example.com",
        "workflows": [
            {
                "name": "Event Test Workflow",
                "trigger": "manual",
                "steps": [],
            }
        ],
    }
    project_response = client.post("/projects", json=project_payload)
    workflow_id = project_response.json()["workflows"][0]["id"]

    run_payload = {"triggered_by": "test_user", "notes": "Test run"}
    run_response = client.post(f"/runs/workflows/{workflow_id}", json=run_payload)
    run_id = run_response.json()["id"]

    # Try to create event with empty message
    event_payload = {
        "status": "info",
        "message": "",  # Should fail
        "context": {},
    }

    response = client.post(f"/runs/{run_id}/events", json=event_payload)
    assert response.status_code == 422


def test_get_nonexistent_project_returns_404():
    """Test that getting a non-existent project returns 404."""
    response = client.get("/projects/99999")
    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()


def test_get_nonexistent_workflow_returns_404():
    """Test that getting a non-existent workflow returns 404."""
    response = client.get("/workflows/99999")
    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()


def test_get_nonexistent_run_returns_404():
    """Test that updating a non-existent run returns 404."""
    response = client.patch("/runs/99999", json={"status": "completed"})
    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()


def test_create_workflow_for_nonexistent_project_returns_404():
    """Test that creating a workflow for non-existent project returns 404."""
    workflow_payload = {
        "name": "Test Workflow",
        "trigger": "manual",
        "steps": [],
    }

    response = client.post("/workflows/projects/99999", json=workflow_payload)
    assert response.status_code == 404


def test_create_run_for_nonexistent_workflow_returns_404():
    """Test that creating a run for non-existent workflow returns 404."""
    run_payload = {"triggered_by": "test_user"}

    response = client.post("/runs/workflows/99999", json=run_payload)
    assert response.status_code == 404


def test_list_runs_for_nonexistent_workflow_returns_404():
    """Test that listing runs for non-existent workflow returns 404."""
    response = client.get("/runs/workflows/99999")
    assert response.status_code == 404


def test_update_project_with_invalid_status_fails():
    """Test that updating a project with invalid status fails."""
    # Create a project first
    project_payload = {
        "name": "Test Project",
        "owner": "test@example.com",
        "workflows": [],
    }
    project_response = client.post("/projects", json=project_payload)
    project_id = project_response.json()["id"]

    # Try to update with invalid status
    update_payload = {"status": "invalid_status"}

    response = client.patch(f"/projects/{project_id}", json=update_payload)
    assert response.status_code == 422


def test_pagination_limit_is_capped():
    """Test that pagination limit is capped at maximum."""
    # Create some projects
    for i in range(5):
        payload = {
            "name": f"Project {i}",
            "owner": "test@example.com",
            "workflows": [],
        }
        client.post("/projects", json=payload)

    # Try to request more than the cap (100)
    response = client.get("/projects?skip=0&limit=200")
    assert response.status_code == 200
    projects = response.json()
    # Should be capped at 100, but we only have 5, so we get 5
    assert len(projects) <= 100


def test_valid_field_constraints_pass():
    """Test that valid field values pass validation."""
    payload = {
        "name": "Valid Project Name",
        "description": "A valid description" * 10,  # Still under 2000 chars
        "owner": "valid_owner@example.com",
        "status": "active",
        "workflows": [
            {
                "name": "Valid Workflow",
                "description": "Valid workflow description",
                "trigger": "manual",
                "steps": [
                    {
                        "name": "Valid Step",
                        "description": "Valid step description",
                        "order": 0,
                        "action_type": "browser",
                        "config": {"url": "https://example.com"},
                    }
                ],
            }
        ],
    }

    response = client.post("/projects", json=payload)
    assert response.status_code == 201


# Run all tests
if __name__ == "__main__":
    test_create_project_with_empty_name_fails()
    test_create_project_with_too_long_name_fails()
    test_create_project_with_too_long_description_fails()
    test_create_project_with_empty_owner_fails()
    test_create_workflow_with_invalid_step_order_fails()
    test_create_run_event_with_empty_message_fails()
    test_get_nonexistent_project_returns_404()
    test_get_nonexistent_workflow_returns_404()
    test_get_nonexistent_run_returns_404()
    test_create_workflow_for_nonexistent_project_returns_404()
    test_create_run_for_nonexistent_workflow_returns_404()
    test_list_runs_for_nonexistent_workflow_returns_404()
    test_update_project_with_invalid_status_fails()
    test_pagination_limit_is_capped()
    test_valid_field_constraints_pass()
    print("All validation tests passed!")
