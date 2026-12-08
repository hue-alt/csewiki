from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from backend.models.media import MediaFile, MediaVersion
from backend.schemas.media import (
    MediaFileCreate,
    MediaFileUpdate,
    MediaInitialVersionCreate,
    MediaVersionCreate,
)
from backend.services._helpers import applyPartialUpdate, commitAndRefresh
from backend.services.exceptions import ConflictError, NotFoundError


async def _getActiveMediaFileForUpdate(db: AsyncSession, mediaFileId: int) -> MediaFile:
    mediaResult = await db.execute(
        select(MediaFile)
        .where(MediaFile.id == mediaFileId, MediaFile.deletedAt.is_(None))
        .with_for_update()
    )
    mediaFile = mediaResult.scalar_one_or_none()
    if mediaFile is None:
        raise NotFoundError(f"active media file with id={mediaFileId} does not exist")
    return mediaFile


async def createMediaFile(db: AsyncSession, data: MediaFileCreate) -> MediaFile:
    mediaFile = MediaFile(
        subjectId=data.subjectId,
        pageId=data.pageId,
        lecturerId=data.lecturerId,
        mediaType=data.mediaType,
        category=data.category,
        subgroupLabel=data.subgroupLabel,
        academicYear=data.academicYear,
        displayName=data.displayName,
    )
    db.add(mediaFile)
    return await commitAndRefresh(
        db, mediaFile, "could not create media file due to a database constraint"
    )


async def createMediaVersion(
    db: AsyncSession,
    data: MediaVersionCreate,
    uploadedById: int,
) -> MediaVersion:
    mediaFile = await _getActiveMediaFileForUpdate(db, data.mediaFileId)

    maxVersionResult = await db.execute(
        select(func.coalesce(func.max(MediaVersion.versionNumber), 0)).where(
            MediaVersion.mediaFileId == data.mediaFileId
        )
    )
    nextVersion = maxVersionResult.scalar_one() + 1

    version = MediaVersion(
        mediaFileId=data.mediaFileId,
        uploadedById=uploadedById,
        versionNumber=nextVersion,
        storageKey=data.storageKey,
        originalFilename=data.originalFilename,
        mimeType=data.mimeType,
        sizeBytes=data.sizeBytes,
        sha256=data.sha256.lower(),
    )
    db.add(version)
    try:
        await db.flush()
        mediaFile.currentVersionId = version.id
        await db.commit()
    except IntegrityError as exc:
        await db.rollback()
        raise ConflictError(
            "could not create media version due to a database constraint"
        ) from exc
    await db.refresh(version)
    return version


async def createMediaFileWithInitialVersion(
    db: AsyncSession,
    mediaData: MediaFileCreate,
    versionData: MediaInitialVersionCreate,
    uploadedById: int,
) -> tuple[MediaFile, MediaVersion]:
    mediaFile = MediaFile(
        subjectId=mediaData.subjectId,
        pageId=mediaData.pageId,
        lecturerId=mediaData.lecturerId,
        mediaType=mediaData.mediaType,
        category=mediaData.category,
        subgroupLabel=mediaData.subgroupLabel,
        academicYear=mediaData.academicYear,
        displayName=mediaData.displayName,
    )
    db.add(mediaFile)
    try:
        await db.flush()
        version = MediaVersion(
            mediaFileId=mediaFile.id,
            uploadedById=uploadedById,
            versionNumber=1,
            storageKey=versionData.storageKey,
            originalFilename=versionData.originalFilename,
            mimeType=versionData.mimeType,
            sizeBytes=versionData.sizeBytes,
            sha256=versionData.sha256.lower(),
        )
        db.add(version)
        await db.flush()
        mediaFile.currentVersionId = version.id
        await db.commit()
    except IntegrityError as exc:
        await db.rollback()
        raise ConflictError(
            "could not create media file with initial version due to a database constraint"
        ) from exc
    await db.refresh(mediaFile)
    await db.refresh(version)
    return mediaFile, version


async def updateMediaFile(
    db: AsyncSession,
    mediaFileId: int,
    data: MediaFileUpdate,
) -> MediaFile:
    """Update metadata of an active media file."""
    mediaFile = await _getActiveMediaFileForUpdate(db, mediaFileId)
    if not applyPartialUpdate(mediaFile, data):
        return mediaFile
    return await commitAndRefresh(
        db, mediaFile, "could not update media file due to a database constraint"
    )


async def setCurrentMediaVersion(
    db: AsyncSession,
    mediaFileId: int,
    versionId: int,
) -> MediaFile:
    """Switch the active version of a media file to an existing version."""
    mediaFile = await _getActiveMediaFileForUpdate(db, mediaFileId)
    versionResult = await db.execute(
        select(MediaVersion.id).where(
            MediaVersion.id == versionId,
            MediaVersion.mediaFileId == mediaFileId,
        )
    )
    if versionResult.scalar_one_or_none() is None:
        raise NotFoundError(
            f"media version with id={versionId} for media file id={mediaFileId} does not exist"
        )

    mediaFile.currentVersionId = versionId
    return await commitAndRefresh(
        db, mediaFile, "could not update current media version due to a database constraint"
    )
