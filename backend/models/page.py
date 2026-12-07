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
from sqlalchemy.dialects.postgresql import JSONB

from backend.core.database import Base
from backend.models.enums import PageType


class Page(Base):
    __tablename__ = "pages"
    __table_args__ = (UniqueConstraint("subject_id", "name_in_url"),)

    id = Column(Integer, primary_key=True)
    subjectId = Column("subject_id", Integer, ForeignKey("subjects.id"), nullable=True)
    nameInUrl = Column("name_in_url", String(160), nullable=False)
    pageType = Column("page_type", Enum(*PageType, name="page_type"), nullable=False)
    pageTitle = Column("page_title", String(220), nullable=False)
    currentRevisionId = Column("current_revision_id", Integer, nullable=True)
    isLocked = Column("is_locked", Boolean, default=False, nullable=False)
    isPublic = Column("is_public", Boolean, default=False, nullable=False)
    deletedAt = Column("deleted_at", DateTime(timezone=True), nullable=True)
    deletedById = Column("deleted_by_id", Integer, ForeignKey("registered_users.id"), nullable=True)


class PageVersion(Base):
    __tablename__ = "page_versions"
    __table_args__ = (UniqueConstraint("page_id", "version_number"),)

    id = Column(Integer, primary_key=True)
    pageId = Column("page_id", Integer, ForeignKey("pages.id", ondelete="CASCADE"), nullable=False)
    versionNumber = Column("version_number", Integer, nullable=False)
    contentFormat = Column("content_format", String(32), nullable=False)
    contentData = Column("content_data", JSONB, nullable=False)
    content = Column(Text, nullable=False)
    createdAt = Column("created_at", DateTime(timezone=True), server_default=func.now(), nullable=False)
    createdById = Column("created_by_id", Integer, ForeignKey("registered_users.id"), nullable=False)
    summary = Column(String(255), nullable=True)
