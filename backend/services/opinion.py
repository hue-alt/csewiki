from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.models.opinion import Opinion
from backend.schemas.opinion import OpinionCreate, OpinionUpdate
from backend.services._helpers import applyPartialUpdate, commitAndRefresh
from backend.services.exceptions import ConflictError, ForbiddenError, NotFoundError


async def _getOwnedActiveOpinion(
    db: AsyncSession,
    opinionId: int,
    authorId: int,
    action: str,
) -> Opinion:
    opinionResult = await db.execute(
        select(Opinion)
        .where(Opinion.id == opinionId, Opinion.deletedAt.is_(None))
        .with_for_update()
    )
    opinion = opinionResult.scalar_one_or_none()
    if opinion is None:
        raise NotFoundError(f"active opinion with id={opinionId} does not exist")
    if opinion.authorId != authorId:
        raise ForbiddenError(f"only the author can {action} this opinion")
    return opinion


async def createOpinion(
    db: AsyncSession,
    data: OpinionCreate,
    authorId: int,
) -> Opinion:
    opinion = Opinion(
        authorId=authorId,
        subjectId=data.subjectId,
        lecturerId=data.lecturerId,
        semesterId=data.semesterId,
        academicYear=data.academicYear,
        category=data.category,
        body=data.body,
    )
    db.add(opinion)
    return await commitAndRefresh(
        db, opinion, "could not create opinion due to a database constraint"
    )


async def updateOpinion(
    db: AsyncSession,
    opinionId: int,
    data: OpinionUpdate,
    authorId: int,
) -> Opinion:
    """Update an active opinion owned by the given author."""
    opinion = await _getOwnedActiveOpinion(db, opinionId, authorId, "update")
    if not applyPartialUpdate(opinion, data):
        return opinion

    if opinion.subjectId is None and opinion.lecturerId is None and opinion.semesterId is None:
        await db.rollback()
        raise ConflictError(
            "at least one of subjectId, lecturerId or semesterId must be provided"
        )

    return await commitAndRefresh(
        db, opinion, "could not update opinion due to a database constraint"
    )


async def softDeleteOpinion(
    db: AsyncSession,
    opinionId: int,
    authorId: int,
) -> Opinion:
    """Soft-delete an active opinion owned by the given author."""
    opinion = await _getOwnedActiveOpinion(db, opinionId, authorId, "delete")
    opinion.deletedAt = datetime.now(UTC)
    opinion.deletedById = authorId
    return await commitAndRefresh(
        db, opinion, "could not delete opinion due to a database constraint"
    )
