from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from backend.models.page import Page, PageVersion
from backend.schemas.page import (
    PageCreate,
    PageInitialVersionCreate,
    PageVersionCreate,
)
from backend.services.exceptions import ConflictError, NotFoundError


async def createPage(db: AsyncSession, data: PageCreate) -> Page:
    page = Page(
        subjectId=data.subjectId,
        nameInUrl=data.nameInUrl,
        pageType=data.pageType,
        pageTitle=data.pageTitle,
        isLocked=False,
        isPublic=data.isPublic,
    )
    db.add(page)
    try:
        await db.commit()
    except IntegrityError as exc:
        await db.rollback()
        raise ConflictError("could not create page due to a database constraint") from exc
    await db.refresh(page)
    return page


async def createPageVersion(
    db: AsyncSession,
    data: PageVersionCreate,
    createdById: int,
) -> PageVersion:
    pageResult = await db.execute(
        select(Page).where(Page.id == data.pageId, Page.deletedAt.is_(None)).with_for_update()
    )
    page = pageResult.scalar_one_or_none()
    if page is None:
        raise NotFoundError(f"active page with id={data.pageId} does not exist")
    if page.isLocked:
        raise ConflictError(f"page with id={data.pageId} is locked for new versions")

    maxVersionResult = await db.execute(
        select(func.coalesce(func.max(PageVersion.versionNumber), 0)).where(
            PageVersion.pageId == data.pageId
        )
    )
    nextVersion = maxVersionResult.scalar_one() + 1

    version = PageVersion(
        pageId=data.pageId,
        versionNumber=nextVersion,
        contentFormat=data.contentFormat,
        contentData=data.contentData,
        content=data.content,
        createdById=createdById,
        summary=data.summary,
    )
    db.add(version)
    try:
        await db.flush()
        page.currentRevisionId = version.id
        await db.commit()
    except IntegrityError as exc:
        await db.rollback()
        raise ConflictError(
            "could not create page version due to a database constraint"
        ) from exc
    await db.refresh(version)
    return version


async def createPageWithInitialVersion(
    db: AsyncSession,
    pageData: PageCreate,
    versionData: PageInitialVersionCreate,
    createdById: int,
) -> tuple[Page, PageVersion]:
    page = Page(
        subjectId=pageData.subjectId,
        nameInUrl=pageData.nameInUrl,
        pageType=pageData.pageType,
        pageTitle=pageData.pageTitle,
        isLocked=False,
        isPublic=pageData.isPublic,
    )
    db.add(page)
    try:
        await db.flush()
        version = PageVersion(
            pageId=page.id,
            versionNumber=1,
            contentFormat=versionData.contentFormat,
            contentData=versionData.contentData,
            content=versionData.content,
            createdById=createdById,
            summary=versionData.summary,
        )
        db.add(version)
        await db.flush()
        page.currentRevisionId = version.id
        await db.commit()
    except IntegrityError as exc:
        await db.rollback()
        raise ConflictError(
            "could not create page with initial version due to a database constraint"
        ) from exc
    await db.refresh(page)
    await db.refresh(version)
    return page, version
