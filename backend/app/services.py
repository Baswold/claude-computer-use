from __future__ import annotations

from datetime import datetime, timedelta
from random import randint

from sqlalchemy.orm import Session

from . import crud, models, schemas


SAMPLE_STEP_LIBRARY = [
    schemas.WorkflowStepCreate(
        name="Collect requirements",
        description="Gather specification docs from connected knowledge base",
        order=0,
        action_type=models.StepType.BROWSER,
        config={"url": "https://intranet.example.com/specs"},
    ),
    schemas.WorkflowStepCreate(
        name="Synthesize plan",
        description="Use Claude to reason over specification and produce task list",
        order=1,
        action_type=models.StepType.API,
        config={"model": "claude-3-7-sonnet", "mode": "plan"},
    ),
    schemas.WorkflowStepCreate(
        name="Execute scripted tasks",
        description="Run infrastructure automation script via bash tool",
        order=2,
        action_type=models.StepType.COMMAND,
        config={"script": "deploy.sh"},
    ),
    schemas.WorkflowStepCreate(
        name="Human review",
        description="Route summary to human operator for validation",
        order=3,
        action_type=models.StepType.HUMAN,
        config={"queue": "automation-qa"},
    ),
]


def seed_demo_data(session: Session) -> None:
    if session.query(models.Project).count():
        return

    project_payload = schemas.ProjectCreate(
        name="Customer onboarding assistant",
        description="Automate onboarding tasks using Claude computer use",
        owner="mira@anthropic.com",
        workflows=[
            schemas.WorkflowCreate(
                name="New account activation",
                description="Spin up customer workspace and notify stakeholders",
                trigger=models.WorkflowTrigger.EVENT,
                steps=SAMPLE_STEP_LIBRARY,
            )
        ],
    )
    project = crud.create_project(session, project_payload)

    run_payload = schemas.AutomationRunCreate(triggered_by="webhook", notes="Initial backfill")
    run = crud.create_run(session, project.workflows[0], run_payload)
    run.status = models.RunStatus.COMPLETED
    run.finished_at = datetime.utcnow() - timedelta(minutes=randint(5, 12))
    session.add(run)
    session.flush()

    for idx, step in enumerate(project.workflows[0].steps):
        crud.append_run_event(
            session,
            run,
            status="completed",
            message=f"Step {idx + 1} completed",
            step=step,
            context={"duration_seconds": randint(45, 180)},
        )

    session.commit()


def simulate_run(session: Session, workflow: models.Workflow, triggered_by: str) -> models.AutomationRun:
    run = crud.create_run(session, workflow, schemas.AutomationRunCreate(triggered_by=triggered_by))
    crud.append_run_event(session, run, status="running", message="Workflow execution started")

    total_duration = 0
    for step in workflow.steps:
        duration = randint(60, 240)
        total_duration += duration
        crud.append_run_event(
            session,
            run,
            status="completed",
            message=f"Step '{step.name}' finished",
            step=step,
            context={"duration_seconds": duration},
        )

    run.status = models.RunStatus.COMPLETED
    run.finished_at = datetime.utcnow() + timedelta(seconds=total_duration)
    session.add(run)
    session.flush()
    session.refresh(run)
    return run
