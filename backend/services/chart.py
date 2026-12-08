from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.models.chart import SubjectChart
from backend.models.enums import ChartType
from backend.models.media import MediaFile
from backend.schemas.chart import SubjectChartCreate, SubjectChartUpdate
from backend.services._helpers import applyPartialUpdate, commitAndRefresh
from backend.services.exceptions import ConflictError, ForbiddenError, NotFoundError


async def _ensureActiveMediaFileExists(db: AsyncSession, mediaFileId: int) -> None:
    mediaResult = await db.execute(
        select(MediaFile.id).where(
            MediaFile.id == mediaFileId,
            MediaFile.deletedAt.is_(None),
        )
    )
    if mediaResult.scalar_one_or_none() is None:
        raise NotFoundError(f"active media file with id={mediaFileId} does not exist")


async def _getOwnedActiveChart(
    db: AsyncSession,
    chartId: int,
    authorId: int,
    action: str,
) -> SubjectChart:
    chartResult = await db.execute(
        select(SubjectChart)
        .where(SubjectChart.id == chartId, SubjectChart.deletedAt.is_(None))
        .with_for_update()
    )
    chart = chartResult.scalar_one_or_none()
    if chart is None:
        raise NotFoundError(f"active subject chart with id={chartId} does not exist")
    if chart.authorId != authorId:
        raise ForbiddenError(f"only the author can {action} this subject chart")
    return chart


async def createSubjectChart(
    db: AsyncSession,
    data: SubjectChartCreate,
    authorId: int,
) -> SubjectChart:
    if data.mediaFileId is not None:
        await _ensureActiveMediaFileExists(db, data.mediaFileId)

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
    return await commitAndRefresh(
        db, chart, "could not create subject chart due to a database constraint"
    )


async def updateSubjectChart(
    db: AsyncSession,
    chartId: int,
    data: SubjectChartUpdate,
    authorId: int,
) -> SubjectChart:
    """Update an active subject chart owned by the given author."""
    chart = await _getOwnedActiveChart(db, chartId, authorId, "update")
    if not applyPartialUpdate(chart, data):
        return chart

    if chart.subjectId is None and chart.semesterId is None:
        await db.rollback()
        raise ConflictError("at least one of subjectId or semesterId must be provided")
    if chart.chartType == ChartType.IMAGE and chart.mediaFileId is None:
        await db.rollback()
        raise ConflictError("mediaFileId is required when chartType is 'image'")
    if chart.chartType != ChartType.IMAGE and chart.data is None:
        await db.rollback()
        raise ConflictError("data is required when chartType is not 'image'")

    if chart.mediaFileId is not None and (
        "mediaFileId" in data.model_fields_set or chart.chartType == ChartType.IMAGE
    ):
        try:
            await _ensureActiveMediaFileExists(db, chart.mediaFileId)
        except NotFoundError:
            await db.rollback()
            raise

    return await commitAndRefresh(
        db, chart, "could not update subject chart due to a database constraint"
    )


async def softDeleteSubjectChart(
    db: AsyncSession,
    chartId: int,
    authorId: int,
) -> SubjectChart:
    """Soft-delete an active subject chart owned by the given author."""
    chart = await _getOwnedActiveChart(db, chartId, authorId, "delete")
    chart.deletedAt = datetime.now(UTC)
    chart.deletedById = authorId
    return await commitAndRefresh(
        db, chart, "could not delete subject chart due to a database constraint"
    )
