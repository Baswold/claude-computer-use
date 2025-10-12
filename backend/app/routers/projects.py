from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from .. import crud, models, schemas
from ..dependencies import db_session

router = APIRouter(prefix="/projects", tags=["projects"])


def _get_project_or_404(session: Session, project_id: int) -> models.Project:
    project = crud.get_project(session, project_id)
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    return project


@router.get("", response_model=list[schemas.ProjectRead])
def list_projects(session: Session = Depends(db_session)):
    return crud.list_projects(session)


@router.post("", response_model=schemas.ProjectRead, status_code=status.HTTP_201_CREATED)
def create_project(payload: schemas.ProjectCreate, session: Session = Depends(db_session)):
    return crud.create_project(session, payload)


@router.get("/{project_id}", response_model=schemas.ProjectRead)
def get_project(project_id: int, session: Session = Depends(db_session)):
    return _get_project_or_404(session, project_id)


@router.patch("/{project_id}", response_model=schemas.ProjectRead)
def update_project(project_id: int, payload: schemas.ProjectUpdate, session: Session = Depends(db_session)):
    project = _get_project_or_404(session, project_id)
    return crud.update_project(session, project, payload)


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project(project_id: int, session: Session = Depends(db_session)):
    project = _get_project_or_404(session, project_id)
    crud.delete_project(session, project)
