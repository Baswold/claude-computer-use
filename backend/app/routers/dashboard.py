from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from .. import crud, schemas
from ..dependencies import db_session

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/metrics", response_model=schemas.DashboardMetrics)
def get_metrics(session: Session = Depends(db_session)):
    return crud.compute_dashboard_metrics(session)
