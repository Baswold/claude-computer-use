from __future__ import annotations

import logging

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from .. import crud, models, schemas
from ..dependencies import db_session
from ..utils import get_or_404

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/projects", tags=["projects"])


@router.get("", response_model=list[schemas.ProjectRead])
def list_projects(skip: int = 0, limit: int = 50, session: Session = Depends(db_session)):
    """
    List automation projects with pagination.

    Args:
        skip: Number of records to skip (for pagination)
        limit: Maximum number of records to return (default: 50, max: 100)
    """
    # Cap the limit at 100 to prevent excessive data retrieval
    limit = min(limit, 100)
    logger.info(f"Listing projects: skip={skip}, limit={limit}")
    return crud.list_projects(session, skip=skip, limit=limit)


@router.post("", response_model=schemas.ProjectRead, status_code=status.HTTP_201_CREATED)
def create_project(payload: schemas.ProjectCreate, session: Session = Depends(db_session)):
    """Create a new automation project."""
    logger.info(f"Creating project: {payload.name}")
    project = crud.create_project(session, payload)
    logger.info(f"Project created: id={project.id}")
    return project


@router.get("/{project_id}", response_model=schemas.ProjectRead)
def get_project(project_id: int, session: Session = Depends(db_session)):
    """Retrieve a single project by ID."""
    return get_or_404(session, models.Project, project_id, "Project not found")


@router.patch("/{project_id}", response_model=schemas.ProjectRead)
def update_project(project_id: int, payload: schemas.ProjectUpdate, session: Session = Depends(db_session)):
    """Update an existing project."""
    project = get_or_404(session, models.Project, project_id, "Project not found")
    logger.info(f"Updating project: id={project_id}")
    return crud.update_project(session, project, payload)


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project(project_id: int, session: Session = Depends(db_session)):
    """Delete a project and all its workflows."""
    project = get_or_404(session, models.Project, project_id, "Project not found")
    logger.info(f"Deleting project: id={project_id}")
    crud.delete_project(session, project)
