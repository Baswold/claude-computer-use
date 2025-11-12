from __future__ import annotations

import logging

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from .. import crud, models, schemas
from ..dependencies import db_session
from ..utils import get_or_404

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/runs", tags=["runs"])


@router.post("/workflows/{workflow_id}", response_model=schemas.AutomationRunRead, status_code=status.HTTP_201_CREATED)
def create_run(workflow_id: int, payload: schemas.AutomationRunCreate, session: Session = Depends(db_session)):
    """Create a new automation run for a workflow."""
    workflow = get_or_404(session, models.Workflow, workflow_id, "Workflow not found")
    logger.info(f"Creating run for workflow: workflow_id={workflow_id}")
    run = crud.create_run(session, workflow, payload)
    crud.append_run_event(session, run, status="pending", message="Run created")
    logger.info(f"Run created: id={run.id}")
    return run


@router.get("/workflows/{workflow_id}", response_model=list[schemas.AutomationRunRead])
def list_runs_for_workflow(workflow_id: int, skip: int = 0, limit: int = 50, session: Session = Depends(db_session)):
    """
    List automation runs for a workflow with pagination.

    Args:
        workflow_id: ID of the workflow
        skip: Number of records to skip (for pagination)
        limit: Maximum number of records to return (default: 50, max: 100)
    """
    workflow = get_or_404(session, models.Workflow, workflow_id, "Workflow not found")
    # Cap the limit at 100 to prevent excessive data retrieval
    limit = min(limit, 100)
    return crud.list_runs_for_workflow(session, workflow_id, skip=skip, limit=limit)


@router.patch("/{run_id}", response_model=schemas.AutomationRunRead)
def update_run(run_id: int, payload: schemas.AutomationRunUpdate, session: Session = Depends(db_session)):
    """Update the status of an automation run."""
    run = get_or_404(session, models.AutomationRun, run_id, "Automation run not found")
    logger.info(f"Updating run: id={run_id}, status={payload.status}")
    updated = crud.update_run(session, run, payload)
    crud.append_run_event(
        session,
        updated,
        status=updated.status.value,
        message=f"Run marked as {updated.status.value}",
    )
    return updated


@router.post("/{run_id}/events", response_model=schemas.AutomationRunRead)
def append_event(run_id: int, event: schemas.RunEventCreate, session: Session = Depends(db_session)):
    """Append a new event to an automation run."""
    run = get_or_404(session, models.AutomationRun, run_id, "Automation run not found")
    step = session.get(models.WorkflowStep, event.step_id) if event.step_id else None
    logger.info(f"Appending event to run: run_id={run_id}, status={event.status}")
    crud.append_run_event(session, run, status=event.status, message=event.message, step=step, context=event.context)
    session.refresh(run)
    return run
