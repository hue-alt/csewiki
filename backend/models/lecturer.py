from sqlalchemy import Column, Enum, ForeignKey, Integer, String, Text, UniqueConstraint

from backend.core.database import Base
from backend.models.enums import TeacherType


class Lecturer(Base):
    __tablename__ = "lecturers"

    id = Column(Integer, primary_key=True)
    nameInUrl = Column("name_in_url", String(128), unique=True, nullable=False)
    academicTitle = Column("academic_title", String(64), nullable=True)
    firstName = Column("first_name", String(100), nullable=False)
    lastName = Column("last_name", String(100), nullable=False)
    emailAddress = Column("email_address", String(255), nullable=True)
    skosUrl = Column("skos_url", Text, nullable=True)
    officeRoom = Column("office_room", String(64), nullable=True)
    additionalInfo = Column("additional_info", Text, nullable=True)


class SubjectLecturer(Base):
    __tablename__ = "subject_lecturers"
    __table_args__ = (UniqueConstraint("subject_id", "lecturer_id", "teaching_type"),)

    id = Column(Integer, primary_key=True)
    subjectId = Column("subject_id", Integer, ForeignKey("subjects.id", ondelete="CASCADE"), nullable=False)
    lecturerId = Column("lecturer_id", Integer, ForeignKey("lecturers.id", ondelete="CASCADE"), nullable=False)
    teachingType = Column("teaching_type", Enum(*TeacherType, name="teacher_type"), nullable=False)
    sinceWhen = Column("since_when", String(32), nullable=True)
