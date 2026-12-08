from typing import TypeVar

from pydantic import BaseModel
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from backend.services.exceptions import ConflictError

ModelT = TypeVar("ModelT")


def applyPartialUpdate(instance: object, data: BaseModel) -> bool:
    """Apply explicitly provided fields from a Pydantic update schema onto an ORM instance."""
    updated = False
    for fieldName in data.model_fields_set:
        setattr(instance, fieldName, getattr(data, fieldName))
        updated = True
    return updated


async def commitAndRefresh(
    db: AsyncSession,
    instance: ModelT,
    conflictMessage: str,
) -> ModelT:
    """Commit the current transaction, converting IntegrityError into ConflictError."""
    try:
        await db.commit()
    except IntegrityError as exc:
        await db.rollback()
        raise ConflictError(conflictMessage) from exc
    await db.refresh(instance)
    return instance
