from __future__ import annotations

import logging

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from .. import crud, schemas
from ..dependencies import db_session

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/metrics", response_model=schemas.DashboardMetrics)
def get_metrics(session: Session = Depends(db_session)):
    """
    Retrieve dashboard metrics including project count, workflow stats, and recent run performance.

    Returns aggregated metrics for the last 7 days of automation runs.
    """
    logger.info("Computing dashboard metrics")
    return crud.compute_dashboard_metrics(session)
