from __future__ import annotations

import logging
from typing import Type, TypeVar

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)

T = TypeVar("T")


def get_or_404(
    session: Session,
    model: Type[T],
    id: int,
    error_message: str | None = None,
) -> T:
    """
    Retrieve an object by ID or raise a 404 HTTPException.

    Args:
        session: Database session
        model: SQLAlchemy model class
        id: Primary key value
        error_message: Custom error message (defaults to "{model.__name__} not found")

    Returns:
        The model instance

    Raises:
        HTTPException: 404 if object not found
    """
    obj = session.get(model, id)
    if not obj:
        message = error_message or f"{model.__name__} not found"
        logger.warning(f"{message}: id={id}")
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=message)
    return obj
