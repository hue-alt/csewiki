from typing import Any

from pydantic import BaseModel, Field, model_validator

from backend.models.enums import ChartType
from backend.schemas.validators import ensureNonNullableFields


class SubjectChartCreate(BaseModel):
    subjectId: int | None = None
    semesterId: int | None = None
    mediaFileId: int | None = None
    title: str = Field(..., min_length=1, max_length=200)
    academicYear: str = Field(..., min_length=1, max_length=16)
    chartType: ChartType
    data: dict[str, Any] | None = None

    @model_validator(mode="after")
    def validateChartTargetAndPayload(self) -> "SubjectChartCreate":
        if self.subjectId is None and self.semesterId is None:
            raise ValueError("at least one of subjectId or semesterId must be provided")
        if self.chartType == ChartType.IMAGE and self.mediaFileId is None:
            raise ValueError("mediaFileId is required when chartType is 'image'")
        if self.chartType != ChartType.IMAGE and self.data is None:
            raise ValueError("data is required when chartType is not 'image'")
        return self


class SubjectChartUpdate(BaseModel):
    subjectId: int | None = None
    semesterId: int | None = None
    mediaFileId: int | None = None
    title: str | None = Field(default=None, min_length=1, max_length=200)
    academicYear: str | None = Field(default=None, min_length=1, max_length=16)
    chartType: ChartType | None = None
    data: dict[str, Any] | None = None

    @model_validator(mode="after")
    def validateNonNullableFields(self) -> "SubjectChartUpdate":
        ensureNonNullableFields(self, ("title", "academicYear", "chartType"))
        return self
