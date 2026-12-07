from sqlalchemy import (
    CHAR,
    BigInteger,
    Column,
    DateTime,
    Enum,
    ForeignKey,
    Integer,
    String,
    UniqueConstraint,
    func,
)

from backend.core.database import Base
from backend.models.enums import MediaContent, MediaType


class MediaFile(Base):
    __tablename__ = "media_files"

    id = Column(Integer, primary_key=True)
    subjectId = Column("subject_id", Integer, ForeignKey("subjects.id"), nullable=True)
    pageId = Column("page_id", Integer, ForeignKey("pages.id"), nullable=True)
    lecturerId = Column("lecturer_id", Integer, ForeignKey("lecturers.id"), nullable=True)
    mediaType = Column("media_type", Enum(*MediaType, name="media_type"), nullable=False)
    category = Column(Enum(*MediaContent, name="media_content"), nullable=False)
    subgroupLabel = Column("subgroup_label", String(120), nullable=True)
    academicYear = Column("academic_year", String(16), nullable=True)
    displayName = Column("display_name", String(255), nullable=False)
    currentVersionId = Column("current_version_id", Integer, nullable=True)
    deletedAt = Column("deleted_at", DateTime(timezone=True), nullable=True)
    deletedById = Column("deleted_by_id", Integer, ForeignKey("registered_users.id"), nullable=True)


class MediaVersion(Base):
    __tablename__ = "media_versions"
    __table_args__ = (UniqueConstraint("media_file_id", "version_number"),)

    id = Column(Integer, primary_key=True)
    mediaFileId = Column("media_file_id", Integer, ForeignKey("media_files.id"), nullable=False)
    uploadedById = Column("uploaded_by_id", Integer, ForeignKey("registered_users.id"), nullable=False)
    versionNumber = Column("version_number", Integer, nullable=False)
    storageKey = Column("storage_key", String(255), unique=True, nullable=False)
    originalFilename = Column("original_filename", String(255), nullable=False)
    mimeType = Column("mime_type", String(120), nullable=False)
    sizeBytes = Column("size_bytes", BigInteger, nullable=False)
    sha256 = Column(CHAR(64), nullable=False)
    createdAt = Column("created_at", DateTime(timezone=True), server_default=func.now(), nullable=False)
