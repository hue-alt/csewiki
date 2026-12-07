from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Column,
    Computed,
    Date,
    DateTime,
    Enum,
    ForeignKey,
    Integer,
    String,
    Text,
    func,
)

from backend.core.database import Base
from backend.models.enums import BanCause, UserType


class EligibleStudent(Base):
    __tablename__ = "eligible_students"
    __table_args__ = (
        CheckConstraint("student_email like '%@student.agh.edu.pl'"),
        CheckConstraint("end_date > start_date"),
    )

    id = Column(Integer, primary_key=True)
    programId = Column("program_id", Integer, ForeignKey("uni_programs.id", ondelete="CASCADE"), nullable=False)
    studentEmail = Column("student_email", String(255), nullable=False)
    studentIndex = Column("student_index", Integer, unique=True, nullable=False)
    studentName = Column("student_name", String(255), nullable=False)
    studentSurname = Column("student_surname", String(255), nullable=False)
    startDate = Column("start_date", Date, nullable=False)
    endDate = Column("end_date", Date, nullable=False)
    accessExpirationDate = Column("access_expiration_date", Date, nullable=False)
    isActive = Column("is_active", Boolean, default=True, nullable=False)


class RegisteredUser(Base):
    __tablename__ = "registered_users"
    __table_args__ = (CheckConstraint("length(username) >= 7"),)

    id = Column(Integer, primary_key=True)
    programId = Column("program_id", Integer, ForeignKey("uni_programs.id"), nullable=False)
    studentIndex = Column("student_index", Integer, ForeignKey("eligible_students.student_index"), unique=True, nullable=False)
    validEmail = Column("valid_email", String(255), Computed("student_index::text || '@student.agh.edu.pl'", persisted=True), unique=True)
    username = Column(String(255), unique=True, nullable=True)
    firstName = Column("first_name", String(255), nullable=False)
    lastName = Column("last_name", String(255), nullable=False)
    passwordHash = Column("password_hash", String(255), nullable=False)
    userType = Column("user_type", Enum(*UserType, name="user_type"), default=UserType.USER, nullable=False)
    isVerified = Column("is_verified", Boolean, default=False, nullable=False)
    isBanned = Column("is_banned", Boolean, default=False, nullable=False)
    banCause = Column("ban_cause", Enum(*BanCause, name="ban_cause"), nullable=True)
    banDetails = Column("ban_details", Text, nullable=True)
    accessExpiresAt = Column("access_expires_at", DateTime(timezone=True), nullable=False)
    createdAt = Column("created_at", DateTime(timezone=True), server_default=func.now(), nullable=False)
    lastLogin = Column("last_login", DateTime(timezone=True), nullable=True)
