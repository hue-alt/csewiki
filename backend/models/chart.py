from sqlalchemy import CheckConstraint, Column, DateTime, Enum, ForeignKey, Integer, String, func
from sqlalchemy.dialects.postgresql import JSONB

from backend.core.database import Base
from backend.models.enums import ChartType


class SubjectChart(Base):
    __tablename__ = "subject_charts"
    __table_args__ = (CheckConstraint("subject_id is not null or semester_id is not null"),)

    id = Column(Integer, primary_key=True)
    subjectId = Column("subject_id", Integer, ForeignKey("subjects.id"), nullable=True)
    semesterId = Column("semester_id", Integer, ForeignKey("semesters.id"), nullable=True)
    authorId = Column("author_id", Integer, ForeignKey("registered_users.id"), nullable=False)
    mediaFileId = Column("media_file_id", Integer, ForeignKey("media_files.id"), nullable=True)
    title = Column(String(200), nullable=False)
    academicYear = Column("academic_year", String(16), nullable=False)
    chartType = Column("chart_type", Enum(*ChartType, name="chart_type"), nullable=False)
    data = Column(JSONB, nullable=True)
    deletedAt = Column("deleted_at", DateTime(timezone=True), nullable=True)
    deletedById = Column("deleted_by_id", Integer, ForeignKey("registered_users.id"), nullable=True)
    createdAt = Column("created_at", DateTime(timezone=True), server_default=func.now(), nullable=False)
