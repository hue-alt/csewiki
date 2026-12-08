from typing import Any

from pydantic import BaseModel, Field, model_validator

from backend.models.enums import PageType
from backend.schemas.validators import ensureNonNullableFields


class PageCreate(BaseModel):
    subjectId: int | None = None
    nameInUrl: str = Field(..., min_length=1, max_length=160)
    pageType: PageType
    pageTitle: str = Field(..., min_length=1, max_length=220)
    isPublic: bool = False


class PageUpdate(BaseModel):
    nameInUrl: str | None = Field(default=None, min_length=1, max_length=160)
    pageTitle: str | None = Field(default=None, min_length=1, max_length=220)
    isPublic: bool | None = None

    @model_validator(mode="after")
    def validateNonNullableFields(self) -> "PageUpdate":
        ensureNonNullableFields(self, ("nameInUrl", "pageTitle", "isPublic"))
        return self


class PageInitialVersionCreate(BaseModel):
    contentFormat: str = Field(..., min_length=1, max_length=32)
    contentData: dict[str, Any]
    content: str = Field(..., min_length=1)
    summary: str | None = Field(default=None, max_length=255)


class PageVersionCreate(PageInitialVersionCreate):
    pageId: int
