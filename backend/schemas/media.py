from pydantic import BaseModel, Field

from backend.models.enums import MediaContent, MediaType


class MediaFileCreate(BaseModel):
    subjectId: int | None = None
    pageId: int | None = None
    lecturerId: int | None = None
    mediaType: MediaType
    category: MediaContent
    subgroupLabel: str | None = Field(default=None, max_length=120)
    academicYear: str | None = Field(default=None, max_length=16)
    displayName: str = Field(..., min_length=1, max_length=255)


class MediaInitialVersionCreate(BaseModel):
    storageKey: str = Field(..., min_length=1, max_length=255)
    originalFilename: str = Field(..., min_length=1, max_length=255)
    mimeType: str = Field(..., min_length=1, max_length=120)
    sizeBytes: int = Field(..., gt=0)
    sha256: str = Field(..., pattern=r"^[0-9a-fA-F]{64}$")


class MediaVersionCreate(MediaInitialVersionCreate):
    mediaFileId: int
