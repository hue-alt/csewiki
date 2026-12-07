from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Enum,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
)

from backend.core.database import Base
from backend.models.enums import UniCycle


class UniProgram(Base):
    __tablename__ = "uni_programs"

    id = Column(Integer, primary_key=True)
    nameInUrl = Column("name_in_url", String(64), unique=True, nullable=False)
    programName = Column("program_name", String(255), nullable=False)
    shortName = Column("short_name", String(16), nullable=False)
    faculty = Column(String(120), nullable=False)
    programCycle = Column("program_cycle", Enum(*UniCycle, name="uni_cycle"), nullable=False)
    programDescription = Column("program_description", Text, nullable=False)
    createdAt = Column("created_at", DateTime(timezone=True), server_default=func.now(), nullable=False)
    isActive = Column("is_active", Boolean, default=True, nullable=False)


class Semester(Base):
    __tablename__ = "semesters"
    __table_args__ = (UniqueConstraint("program_id", "num_of_semester"),)

    id = Column(Integer, primary_key=True)
    programId = Column("program_id", Integer, ForeignKey("uni_programs.id", ondelete="CASCADE"), nullable=False)
    numOfSemester = Column("num_of_semester", Integer, nullable=False)
    year = Column(Integer, nullable=False)
    cycle = Column(Enum(*UniCycle, name="uni_cycle"), nullable=False)
    name = Column(String(100), nullable=False)
