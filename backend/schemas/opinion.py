from pydantic import BaseModel, Field, model_validator

from backend.schemas.validators import ensureNonNullableFields


class OpinionCreate(BaseModel):
    subjectId: int | None = None
    lecturerId: int | None = None
    semesterId: int | None = None
    academicYear: str = Field(..., min_length=1, max_length=16)
    category: str = Field(..., min_length=1, max_length=32)
    body: str = Field(..., min_length=1)

    @model_validator(mode="after")
    def validateTargetPresent(self) -> "OpinionCreate":
        if self.subjectId is None and self.lecturerId is None and self.semesterId is None:
            raise ValueError(
                "at least one of subjectId, lecturerId or semesterId must be provided"
            )
        return self


class OpinionUpdate(BaseModel):
    subjectId: int | None = None
    lecturerId: int | None = None
    semesterId: int | None = None
    academicYear: str | None = Field(default=None, min_length=1, max_length=16)
    category: str | None = Field(default=None, min_length=1, max_length=32)
    body: str | None = Field(default=None, min_length=1)

    @model_validator(mode="after")
    def validateNonNullableFields(self) -> "OpinionUpdate":
        ensureNonNullableFields(self, ("academicYear", "category", "body"))
        return self
