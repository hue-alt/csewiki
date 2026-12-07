from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from backend.models.chart import SubjectChart
from backend.models.media import MediaFile
from backend.schemas.chart import SubjectChartCreate
from backend.services.exceptions import ConflictError, NotFoundError


async def createSubjectChart(
    db: AsyncSession,
    data: SubjectChartCreate,
    authorId: int,
) -> SubjectChart:
    if data.mediaFileId is not None:
        mediaResult = await db.execute(
            select(MediaFile.id).where(
                MediaFile.id == data.mediaFileId,
                MediaFile.deletedAt.is_(None),
            )
        )
        if mediaResult.scalar_one_or_none() is None:
            raise NotFoundError(f"active media file with id={data.mediaFileId} does not exist")

    chart = SubjectChart(
        subjectId=data.subjectId,
        semesterId=data.semesterId,
        authorId=authorId,
        mediaFileId=data.mediaFileId,
        title=data.title,
        academicYear=data.academicYear,
        chartType=data.chartType,
        data=data.data,
    )
    db.add(chart)
    try:
        await db.commit()
    except IntegrityError as exc:
        await db.rollback()
        raise ConflictError(
            "could not create subject chart due to a database constraint"
        ) from exc
    await db.refresh(chart)
    return chart
