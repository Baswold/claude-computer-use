from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from .. import crud, models, schemas
from ..dependencies import db_session

router = APIRouter(prefix="/workflows", tags=["workflows"])


def _get_workflow_or_404(session: Session, workflow_id: int) -> models.Workflow:
    workflow = crud.get_workflow(session, workflow_id)
    if not workflow:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workflow not found")
    return workflow


@router.post("/projects/{project_id}", response_model=schemas.WorkflowRead, status_code=status.HTTP_201_CREATED)
def create_workflow_for_project(project_id: int, payload: schemas.WorkflowCreate, session: Session = Depends(db_session)):
    project = crud.get_project(session, project_id)
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    workflow = crud.create_workflow(session, payload, project)
    return workflow


@router.get("/{workflow_id}", response_model=schemas.WorkflowRead)
def get_workflow(workflow_id: int, session: Session = Depends(db_session)):
    return _get_workflow_or_404(session, workflow_id)


@router.patch("/{workflow_id}", response_model=schemas.WorkflowRead)
def update_workflow(workflow_id: int, payload: schemas.WorkflowUpdate, session: Session = Depends(db_session)):
    workflow = _get_workflow_or_404(session, workflow_id)
    return crud.update_workflow(session, workflow, payload)
