from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from backend.models.page import Page, PageVersion
from backend.schemas.page import (
    PageCreate,
    PageInitialVersionCreate,
    PageUpdate,
    PageVersionCreate,
)
from backend.services._helpers import applyPartialUpdate, commitAndRefresh
from backend.services.exceptions import ConflictError, NotFoundError


async def _getEditablePage(db: AsyncSession, pageId: int, lockedMessage: str) -> Page:
    pageResult = await db.execute(
        select(Page).where(Page.id == pageId, Page.deletedAt.is_(None)).with_for_update()
    )
    page = pageResult.scalar_one_or_none()
    if page is None:
        raise NotFoundError(f"active page with id={pageId} does not exist")
    if page.isLocked:
        raise ConflictError(lockedMessage)
    return page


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
    return await commitAndRefresh(db, page, "could not create page due to a database constraint")


async def createPageVersion(
    db: AsyncSession,
    data: PageVersionCreate,
    createdById: int,
) -> PageVersion:
    page = await _getEditablePage(
        db, data.pageId, f"page with id={data.pageId} is locked for new versions"
    )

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


async def updatePage(db: AsyncSession, pageId: int, data: PageUpdate) -> Page:
    """Update metadata of an active, unlocked page."""
    page = await _getEditablePage(db, pageId, f"page with id={pageId} is locked for updates")
    if not applyPartialUpdate(page, data):
        return page
    return await commitAndRefresh(db, page, "could not update page due to a database constraint")


async def setCurrentPageVersion(db: AsyncSession, pageId: int, versionId: int) -> Page:
    """Switch the active revision of an unlocked page to an existing version."""
    page = await _getEditablePage(
        db, pageId, f"page with id={pageId} is locked for revision changes"
    )
    versionResult = await db.execute(
        select(PageVersion.id).where(
            PageVersion.id == versionId,
            PageVersion.pageId == pageId,
        )
    )
    if versionResult.scalar_one_or_none() is None:
        raise NotFoundError(f"page version with id={versionId} for page id={pageId} does not exist")

    page.currentRevisionId = versionId
    return await commitAndRefresh(
        db, page, "could not update current page revision due to a database constraint"
    )
