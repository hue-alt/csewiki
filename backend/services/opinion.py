from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from backend.models.opinion import Opinion
from backend.schemas.opinion import OpinionCreate
from backend.services.exceptions import ConflictError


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
    try:
        await db.commit()
    except IntegrityError as exc:
        await db.rollback()
        raise ConflictError("could not create opinion due to a database constraint") from exc
    await db.refresh(opinion)
    return opinion
