from sqlalchemy import Column, DateTime, Enum, ForeignKey, Integer, Text, func

from backend.core.database import Base
from backend.models.enums import ModeratorAction, ModeratorTargets


class ModerationLog(Base):
    __tablename__ = "moderation_logs"

    id = Column(Integer, primary_key=True)
    moderatorId = Column("moderator_id", Integer, ForeignKey("registered_users.id"), nullable=False)
    moderatorAction = Column("moderator_action", Enum(*ModeratorAction, name="moderator_action"), nullable=False)
    targetType = Column("target_type", Enum(*ModeratorTargets, name="moderator_targets"), nullable=False)
    targetId = Column("target_id", Integer, nullable=False)
    actionDetails = Column("action_details", Text, nullable=True)
    reasonForAction = Column("reason_for_action", Text, nullable=True)
    actionTimestamp = Column("action_timestamp", DateTime(timezone=True), server_default=func.now(), nullable=False)
