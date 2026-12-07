from sqlalchemy import CheckConstraint, Column, DateTime, ForeignKey, Integer, String, Text, func

from backend.core.database import Base


class Opinion(Base):
    __tablename__ = "opinions"
    __table_args__ = (
        CheckConstraint(
            "subject_id is not null or lecturer_id is not null or semester_id is not null"
        ),
    )

    id = Column(Integer, primary_key=True)
    authorId = Column("author_id", Integer, ForeignKey("registered_users.id"), nullable=False)
    subjectId = Column("subject_id", Integer, ForeignKey("subjects.id"), nullable=True)
    lecturerId = Column("lecturer_id", Integer, ForeignKey("lecturers.id"), nullable=True)
    semesterId = Column("semester_id", Integer, ForeignKey("semesters.id"), nullable=True)
    academicYear = Column("academic_year", String(16), nullable=False)
    category = Column(String(32), nullable=False)
    body = Column(Text, nullable=False)
    deletedAt = Column("deleted_at", DateTime(timezone=True), nullable=True)
    deletedById = Column("deleted_by_id", Integer, ForeignKey("registered_users.id"), nullable=True)
    createdAt = Column("created_at", DateTime(timezone=True), server_default=func.now(), nullable=False)
