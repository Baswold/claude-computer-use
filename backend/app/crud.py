from __future__ import annotations

from datetime import datetime, timedelta
from typing import Iterable, List, Optional

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from . import models, schemas


def create_project(session: Session, payload: schemas.ProjectCreate) -> models.Project:
    project = models.Project(
        name=payload.name,
        description=payload.description,
        owner=payload.owner,
        status=payload.status,
    )
    session.add(project)
    session.flush()

    for workflow_payload in payload.workflows:
        workflow = create_workflow(session, workflow_payload, project)
        project.workflows.append(workflow)

    session.refresh(project)
    return project


def list_projects(session: Session, skip: int = 0, limit: int = 50) -> List[models.Project]:
    """List projects with pagination support."""
    return session.scalars(
        select(models.Project)
        .order_by(models.Project.created_at.desc())
        .offset(skip)
        .limit(limit)
    ).all()


def get_project(session: Session, project_id: int) -> Optional[models.Project]:
    return session.get(models.Project, project_id)


def update_project(session: Session, project: models.Project, payload: schemas.ProjectUpdate) -> models.Project:
    for attr, value in payload.model_dump(exclude_unset=True).items():
        setattr(project, attr, value)
    session.add(project)
    session.flush()
    session.refresh(project)
    return project


def delete_project(session: Session, project: models.Project) -> None:
    session.delete(project)


def create_workflow(
    session: Session, payload: schemas.WorkflowCreate, project: Optional[models.Project] = None
) -> models.Workflow:
    project_id = project.id if project else None
    workflow = models.Workflow(
        project_id=project_id,
        name=payload.name,
        description=payload.description,
        trigger=payload.trigger,
    )
    if project_id is None:
        raise ValueError("Project ID is required when creating workflow without parent project instance")

    session.add(workflow)
    session.flush()

    for order, step_payload in enumerate(payload.steps):
        workflow.steps.append(
            models.WorkflowStep(
                workflow_id=workflow.id,
                name=step_payload.name,
                description=step_payload.description,
                order=step_payload.order if step_payload.order is not None else order,
                action_type=step_payload.action_type,
                config=step_payload.config,
            )
        )

    session.flush()
    session.refresh(workflow)
    return workflow


def update_workflow(session: Session, workflow: models.Workflow, payload: schemas.WorkflowUpdate) -> models.Workflow:
    data = payload.model_dump(exclude_unset=True)
    steps = data.pop("steps", None)

    for attr, value in data.items():
        setattr(workflow, attr, value)

    if steps is not None:
        workflow.steps.clear()
        for step_payload in steps:
            workflow.steps.append(
                models.WorkflowStep(
                    workflow_id=workflow.id,
                    name=step_payload.name,
                    description=step_payload.description,
                    order=step_payload.order,
                    action_type=step_payload.action_type,
                    config=step_payload.config,
                )
            )

    session.add(workflow)
    session.flush()
    session.refresh(workflow)
    return workflow


def get_workflow(session: Session, workflow_id: int) -> Optional[models.Workflow]:
    return session.get(models.Workflow, workflow_id)


def create_run(session: Session, workflow: models.Workflow, payload: schemas.AutomationRunCreate) -> models.AutomationRun:
    run = models.AutomationRun(
        workflow_id=workflow.id,
        triggered_by=payload.triggered_by,
        notes=payload.notes,
        status=models.RunStatus.PENDING,
    )
    session.add(run)
    session.flush()
    session.refresh(run)
    return run


def update_run(session: Session, run: models.AutomationRun, payload: schemas.AutomationRunUpdate) -> models.AutomationRun:
    for attr, value in payload.model_dump(exclude_unset=True).items():
        setattr(run, attr, value)
    if run.status in {models.RunStatus.COMPLETED, models.RunStatus.FAILED, models.RunStatus.CANCELLED}:
        run.finished_at = datetime.utcnow()
    session.add(run)
    session.flush()
    session.refresh(run)
    return run


def append_run_event(
    session: Session,
    run: models.AutomationRun,
    status: str,
    message: str,
    *,
    step: Optional[models.WorkflowStep] = None,
    context: Optional[dict] = None,
) -> models.RunEvent:
    event = models.RunEvent(
        run_id=run.id,
        step_id=step.id if step else None,
        status=status,
        message=message,
        context=context or {},
    )
    session.add(event)
    session.flush()
    session.refresh(event)
    return event


def list_runs_for_workflow(session: Session, workflow_id: int, skip: int = 0, limit: int = 50) -> List[models.AutomationRun]:
    """List automation runs for a workflow with pagination support."""
    stmt = (
        select(models.AutomationRun)
        .where(models.AutomationRun.workflow_id == workflow_id)
        .order_by(models.AutomationRun.started_at.desc())
        .offset(skip)
        .limit(limit)
    )
    return session.scalars(stmt).all()


def compute_dashboard_metrics(session: Session) -> schemas.DashboardMetrics:
    """
    Compute dashboard metrics efficiently using SQL aggregations.

    Optimized to avoid loading all runs into memory by using database-level aggregations.
    """
    total_projects = session.scalar(select(func.count(models.Project.id))) or 0
    active_workflows = session.scalar(
        select(func.count(models.Workflow.id)).join(models.Project).where(models.Project.status == models.ProjectStatus.ACTIVE)
    ) or 0

    seven_days_ago = datetime.utcnow() - timedelta(days=7)

    # Count total runs in last 7 days using SQL
    runs_last_7_days = session.scalar(
        select(func.count(models.AutomationRun.id)).where(
            models.AutomationRun.started_at >= seven_days_ago
        )
    ) or 0

    # Count successful runs using SQL
    successful_runs = session.scalar(
        select(func.count(models.AutomationRun.id)).where(
            (models.AutomationRun.started_at >= seven_days_ago) &
            (models.AutomationRun.status == models.RunStatus.COMPLETED)
        )
    ) or 0

    # Calculate average runtime using SQL aggregation (only for completed runs with finished_at)
    # Using julianday for SQLite compatibility, or EXTRACT(EPOCH) for PostgreSQL
    avg_runtime_seconds = session.scalar(
        select(
            func.avg(
                func.julianday(models.AutomationRun.finished_at) -
                func.julianday(models.AutomationRun.started_at)
            ) * 86400  # Convert days to seconds
        ).where(
            (models.AutomationRun.started_at >= seven_days_ago) &
            (models.AutomationRun.finished_at.is_not(None))
        )
    )

    success_rate = (successful_runs / runs_last_7_days * 100) if runs_last_7_days else 0.0
    average_run_time_minutes = (avg_runtime_seconds / 60) if avg_runtime_seconds else 0.0

    return schemas.DashboardMetrics(
        total_projects=total_projects,
        active_workflows=active_workflows,
        runs_last_7_days=runs_last_7_days,
        success_rate=round(success_rate, 2),
        average_run_time_minutes=round(average_run_time_minutes, 2),
    )
