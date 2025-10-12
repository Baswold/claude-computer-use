from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from .. import crud, models, schemas
from ..dependencies import db_session

router = APIRouter(prefix="/runs", tags=["runs"])


def _get_run_or_404(session: Session, run_id: int) -> models.AutomationRun:
    run = session.get(models.AutomationRun, run_id)
    if not run:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Automation run not found")
    return run


@router.post("/workflows/{workflow_id}", response_model=schemas.AutomationRunRead, status_code=status.HTTP_201_CREATED)
def create_run(workflow_id: int, payload: schemas.AutomationRunCreate, session: Session = Depends(db_session)):
    workflow = crud.get_workflow(session, workflow_id)
    if not workflow:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workflow not found")
    run = crud.create_run(session, workflow, payload)
    crud.append_run_event(session, run, status="pending", message="Run created")
    return run


@router.get("/workflows/{workflow_id}", response_model=list[schemas.AutomationRunRead])
def list_runs_for_workflow(workflow_id: int, session: Session = Depends(db_session)):
    workflow = crud.get_workflow(session, workflow_id)
    if not workflow:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workflow not found")
    return crud.list_runs_for_workflow(session, workflow_id)


@router.patch("/{run_id}", response_model=schemas.AutomationRunRead)
def update_run(run_id: int, payload: schemas.AutomationRunUpdate, session: Session = Depends(db_session)):
    run = _get_run_or_404(session, run_id)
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
    run = _get_run_or_404(session, run_id)
    step = session.get(models.WorkflowStep, event.step_id) if event.step_id else None
    crud.append_run_event(session, run, status=event.status, message=event.message, step=step, context=event.context)
    session.refresh(run)
    return run
