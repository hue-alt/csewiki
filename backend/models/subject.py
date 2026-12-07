from sqlalchemy import Boolean, Column, Enum, ForeignKey, Integer, String, Text

from backend.core.database import Base
from backend.models.enums import SubjectType


class Subject(Base):
    __tablename__ = "subjects"

    id = Column(Integer, primary_key=True)
    nameInUrl = Column("name_in_url", String(128), unique=True, nullable=False)
    semesterId = Column("semester_id", Integer, ForeignKey("semesters.id", ondelete="CASCADE"), nullable=False)
    subjectName = Column("subject_name", String(255), nullable=False)
    shortName = Column("short_name", String(32), nullable=False)
    subjectType = Column("subject_type", Enum(*SubjectType, name="subject_type"), nullable=False)
    trackName = Column("track_name", String(120), nullable=True)
    subjectDescription = Column("subject_description", Text, nullable=True)
    subjectEcts = Column("subject_ects", Integer, nullable=True)
    subjectHours = Column("subject_hours", Integer, nullable=False)
    externalFaculty = Column("external_faculty", String(64), nullable=True)
    isActive = Column("is_active", Boolean, default=True, nullable=False)
    hasExam = Column("has_exam", Boolean, default=False, nullable=False)
