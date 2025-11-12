from __future__ import annotations

import os
from datetime import datetime, timedelta
from pathlib import Path
import sys

BASE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE_DIR))

TEST_DB = Path(__file__).parent / "test_crud.db"
if TEST_DB.exists():
    TEST_DB.unlink()

os.environ["ORCHESTRATOR_DB_URL"] = f"sqlite:///{TEST_DB}"
os.environ["ORCHESTRATOR_SKIP_SEED"] = "1"

from app import crud, models, schemas  # noqa: E402
from app.database import Base, SessionLocal, engine  # noqa: E402

Base.metadata.create_all(bind=engine)


def get_test_session():
    """Create a test database session."""
    session = SessionLocal()
    try:
        yield session
    finally:
        session.rollback()
        session.close()


def test_create_and_get_project():
    """Test creating and retrieving a project."""
    session = next(get_test_session())

    payload = schemas.ProjectCreate(
        name="Test Project",
        description="A test project",
        owner="test@example.com",
        status=models.ProjectStatus.ACTIVE,
        workflows=[],
    )

    project = crud.create_project(session, payload)
    assert project.id is not None
    assert project.name == "Test Project"
    assert project.owner == "test@example.com"

    retrieved = crud.get_project(session, project.id)
    assert retrieved is not None
    assert retrieved.id == project.id
    assert retrieved.name == project.name


def test_list_projects_with_pagination():
    """Test listing projects with pagination."""
    session = next(get_test_session())

    # Create multiple projects
    for i in range(5):
        payload = schemas.ProjectCreate(
            name=f"Project {i}",
            description=f"Description {i}",
            owner="test@example.com",
            status=models.ProjectStatus.ACTIVE,
            workflows=[],
        )
        crud.create_project(session, payload)

    # Test pagination
    page1 = crud.list_projects(session, skip=0, limit=2)
    assert len(page1) == 2

    page2 = crud.list_projects(session, skip=2, limit=2)
    assert len(page2) == 2

    # Ensure different results
    assert page1[0].id != page2[0].id


def test_update_project():
    """Test updating a project."""
    session = next(get_test_session())

    payload = schemas.ProjectCreate(
        name="Original Name",
        description="Original description",
        owner="test@example.com",
        workflows=[],
    )

    project = crud.create_project(session, payload)

    update_payload = schemas.ProjectUpdate(
        name="Updated Name", status=models.ProjectStatus.ARCHIVED
    )

    updated = crud.update_project(session, project, update_payload)
    assert updated.name == "Updated Name"
    assert updated.status == models.ProjectStatus.ARCHIVED
    assert updated.owner == "test@example.com"  # Unchanged


def test_delete_project():
    """Test deleting a project."""
    session = next(get_test_session())

    payload = schemas.ProjectCreate(
        name="To Delete",
        description="Will be deleted",
        owner="test@example.com",
        workflows=[],
    )

    project = crud.create_project(session, payload)
    project_id = project.id

    crud.delete_project(session, project)
    session.commit()

    retrieved = crud.get_project(session, project_id)
    assert retrieved is None


def test_create_workflow_with_steps():
    """Test creating a workflow with steps."""
    session = next(get_test_session())

    # Create project first
    project_payload = schemas.ProjectCreate(
        name="Workflow Test Project",
        description="For testing workflows",
        owner="test@example.com",
        workflows=[],
    )
    project = crud.create_project(session, payload=project_payload)

    # Create workflow with steps
    workflow_payload = schemas.WorkflowCreate(
        name="Test Workflow",
        description="A test workflow",
        trigger=models.WorkflowTrigger.MANUAL,
        steps=[
            schemas.WorkflowStepCreate(
                name="Step 1",
                description="First step",
                order=0,
                action_type=models.StepType.BROWSER,
                config={"url": "https://example.com"},
            ),
            schemas.WorkflowStepCreate(
                name="Step 2",
                description="Second step",
                order=1,
                action_type=models.StepType.API_CALL,
                config={"endpoint": "/api/test"},
            ),
        ],
    )

    workflow = crud.create_workflow(session, workflow_payload, project)
    assert workflow.id is not None
    assert len(workflow.steps) == 2
    assert workflow.steps[0].name == "Step 1"
    assert workflow.steps[1].name == "Step 2"


def test_update_workflow():
    """Test updating a workflow."""
    session = next(get_test_session())

    # Create project and workflow
    project_payload = schemas.ProjectCreate(
        name="Update Test Project",
        owner="test@example.com",
        workflows=[],
    )
    project = crud.create_project(session, payload=project_payload)

    workflow_payload = schemas.WorkflowCreate(
        name="Original Workflow",
        trigger=models.WorkflowTrigger.MANUAL,
        steps=[],
    )
    workflow = crud.create_workflow(session, workflow_payload, project)

    # Update workflow
    update_payload = schemas.WorkflowUpdate(
        name="Updated Workflow",
        trigger=models.WorkflowTrigger.SCHEDULED,
    )

    updated = crud.update_workflow(session, workflow, update_payload)
    assert updated.name == "Updated Workflow"
    assert updated.trigger == models.WorkflowTrigger.SCHEDULED


def test_create_and_update_run():
    """Test creating and updating an automation run."""
    session = next(get_test_session())

    # Create project and workflow
    project_payload = schemas.ProjectCreate(
        name="Run Test Project",
        owner="test@example.com",
        workflows=[
            schemas.WorkflowCreate(
                name="Run Test Workflow",
                trigger=models.WorkflowTrigger.MANUAL,
                steps=[],
            )
        ],
    )
    project = crud.create_project(session, payload=project_payload)
    workflow = project.workflows[0]

    # Create run
    run_payload = schemas.AutomationRunCreate(
        triggered_by="test_user", notes="Test run"
    )
    run = crud.create_run(session, workflow, run_payload)

    assert run.id is not None
    assert run.status == models.RunStatus.PENDING
    assert run.triggered_by == "test_user"

    # Update run status
    update_payload = schemas.AutomationRunUpdate(status=models.RunStatus.COMPLETED)
    updated_run = crud.update_run(session, run, update_payload)

    assert updated_run.status == models.RunStatus.COMPLETED
    assert updated_run.finished_at is not None


def test_append_run_event():
    """Test appending events to a run."""
    session = next(get_test_session())

    # Create necessary objects
    project_payload = schemas.ProjectCreate(
        name="Event Test Project",
        owner="test@example.com",
        workflows=[
            schemas.WorkflowCreate(
                name="Event Test Workflow",
                steps=[
                    schemas.WorkflowStepCreate(
                        name="Test Step",
                        order=0,
                        action_type=models.StepType.BROWSER,
                        config={},
                    )
                ],
            )
        ],
    )
    project = crud.create_project(session, payload=project_payload)
    workflow = project.workflows[0]
    step = workflow.steps[0]

    run_payload = schemas.AutomationRunCreate(triggered_by="test")
    run = crud.create_run(session, workflow, run_payload)

    # Append event
    event = crud.append_run_event(
        session,
        run,
        status="info",
        message="Test event message",
        step=step,
        context={"key": "value"},
    )

    assert event.id is not None
    assert event.message == "Test event message"
    assert event.step_id == step.id
    assert event.context == {"key": "value"}


def test_list_runs_for_workflow_with_pagination():
    """Test listing runs for a workflow with pagination."""
    session = next(get_test_session())

    # Create project and workflow
    project_payload = schemas.ProjectCreate(
        name="Pagination Test Project",
        owner="test@example.com",
        workflows=[
            schemas.WorkflowCreate(
                name="Pagination Test Workflow",
                steps=[],
            )
        ],
    )
    project = crud.create_project(session, payload=project_payload)
    workflow = project.workflows[0]

    # Create multiple runs
    for i in range(5):
        run_payload = schemas.AutomationRunCreate(
            triggered_by=f"user_{i}", notes=f"Run {i}"
        )
        crud.create_run(session, workflow, run_payload)

    # Test pagination
    page1 = crud.list_runs_for_workflow(session, workflow.id, skip=0, limit=2)
    assert len(page1) == 2

    page2 = crud.list_runs_for_workflow(session, workflow.id, skip=2, limit=2)
    assert len(page2) == 2


def test_dashboard_metrics_calculation():
    """Test dashboard metrics calculation."""
    session = next(get_test_session())

    # Create project with workflow
    project_payload = schemas.ProjectCreate(
        name="Metrics Test Project",
        owner="test@example.com",
        status=models.ProjectStatus.ACTIVE,
        workflows=[
            schemas.WorkflowCreate(
                name="Metrics Test Workflow",
                steps=[],
            )
        ],
    )
    project = crud.create_project(session, payload=project_payload)
    workflow = project.workflows[0]

    # Create some runs
    for i in range(3):
        run_payload = schemas.AutomationRunCreate(triggered_by="scheduler")
        run = crud.create_run(session, workflow, run_payload)

        # Mark as completed
        update_payload = schemas.AutomationRunUpdate(status=models.RunStatus.COMPLETED)
        crud.update_run(session, run, update_payload)

    # Create one failed run
    failed_run_payload = schemas.AutomationRunCreate(triggered_by="scheduler")
    failed_run = crud.create_run(session, workflow, failed_run_payload)
    failed_update = schemas.AutomationRunUpdate(status=models.RunStatus.FAILED)
    crud.update_run(session, failed_run, failed_update)

    # Get metrics
    metrics = crud.compute_dashboard_metrics(session)

    assert metrics.total_projects >= 1
    assert metrics.active_workflows >= 1
    assert metrics.runs_last_7_days >= 4
    # Success rate should be 75% (3 out of 4)
    assert 70 <= metrics.success_rate <= 80


def test_cascade_delete_project_deletes_workflows():
    """Test that deleting a project cascades to workflows."""
    session = next(get_test_session())

    # Create project with workflows
    project_payload = schemas.ProjectCreate(
        name="Cascade Test Project",
        owner="test@example.com",
        workflows=[
            schemas.WorkflowCreate(
                name="Workflow to be deleted",
                steps=[],
            )
        ],
    )
    project = crud.create_project(session, payload=project_payload)
    workflow_id = project.workflows[0].id

    # Delete project
    crud.delete_project(session, project)
    session.commit()

    # Verify workflow is also deleted
    workflow = crud.get_workflow(session, workflow_id)
    assert workflow is None


# Run all tests
if __name__ == "__main__":
    test_create_and_get_project()
    test_list_projects_with_pagination()
    test_update_project()
    test_delete_project()
    test_create_workflow_with_steps()
    test_update_workflow()
    test_create_and_update_run()
    test_append_run_event()
    test_list_runs_for_workflow_with_pagination()
    test_dashboard_metrics_calculation()
    test_cascade_delete_project_deletes_workflows()
    print("All CRUD tests passed!")
