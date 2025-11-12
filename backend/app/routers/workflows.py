from __future__ import annotations

import logging

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from .. import crud, models, schemas
from ..dependencies import db_session
from ..utils import get_or_404

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/workflows", tags=["workflows"])


@router.post("/projects/{project_id}", response_model=schemas.WorkflowRead, status_code=status.HTTP_201_CREATED)
def create_workflow_for_project(project_id: int, payload: schemas.WorkflowCreate, session: Session = Depends(db_session)):
    """Create a new workflow for a project."""
    project = get_or_404(session, models.Project, project_id, "Project not found")
    logger.info(f"Creating workflow for project: project_id={project_id}, name={payload.name}")
    workflow = crud.create_workflow(session, payload, project)
    logger.info(f"Workflow created: id={workflow.id}")
    return workflow


@router.get("/{workflow_id}", response_model=schemas.WorkflowRead)
def get_workflow(workflow_id: int, session: Session = Depends(db_session)):
    """Retrieve a single workflow by ID."""
    return get_or_404(session, models.Workflow, workflow_id, "Workflow not found")


@router.patch("/{workflow_id}", response_model=schemas.WorkflowRead)
def update_workflow(workflow_id: int, payload: schemas.WorkflowUpdate, session: Session = Depends(db_session)):
    """Update an existing workflow."""
    workflow = get_or_404(session, models.Workflow, workflow_id, "Workflow not found")
    logger.info(f"Updating workflow: id={workflow_id}")
    return crud.update_workflow(session, workflow, payload)
