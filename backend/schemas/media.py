from pydantic import BaseModel, Field, model_validator

from backend.models.enums import MediaContent, MediaType
from backend.schemas.validators import ensureNonNullableFields


class MediaFileCreate(BaseModel):
    subjectId: int | None = None
    pageId: int | None = None
    lecturerId: int | None = None
    mediaType: MediaType
    category: MediaContent
    subgroupLabel: str | None = Field(default=None, max_length=120)
    academicYear: str | None = Field(default=None, max_length=16)
    displayName: str = Field(..., min_length=1, max_length=255)


class MediaFileUpdate(BaseModel):
    subjectId: int | None = None
    pageId: int | None = None
    lecturerId: int | None = None
    mediaType: MediaType | None = None
    category: MediaContent | None = None
    subgroupLabel: str | None = Field(default=None, max_length=120)
    academicYear: str | None = Field(default=None, max_length=16)
    displayName: str | None = Field(default=None, min_length=1, max_length=255)

    @model_validator(mode="after")
    def validateNonNullableFields(self) -> "MediaFileUpdate":
        ensureNonNullableFields(self, ("mediaType", "category", "displayName"))
        return self


class MediaInitialVersionCreate(BaseModel):
    storageKey: str = Field(..., min_length=1, max_length=255)
    originalFilename: str = Field(..., min_length=1, max_length=255)
    mimeType: str = Field(..., min_length=1, max_length=120)
    sizeBytes: int = Field(..., gt=0)
    sha256: str = Field(..., pattern=r"^[0-9a-fA-F]{64}$")


class MediaVersionCreate(MediaInitialVersionCreate):
    mediaFileId: int
