"""
Notification model.

ADAPT THIS IMPORT to wherever your declarative Base lives, e.g.:
    from app.db.base_class import Base
"""

import enum
from datetime import datetime

from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Enum, JSON, Text
from sqlalchemy.orm import relationship

from app.core.database import Base  # <-- adjust path to your project


class NotificationType(str, enum.Enum):
    USER_REGISTERED = "user_registered"
    USER_LOGIN = "user_login"
    ORDER_PLACED = "order_placed"
    ORDER_FAILED = "order_failed"
    PAYMENT_FAILED = "payment_failed"
    SYSTEM = "system"
    CUSTOM = "custom"


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, autoincrement=True)

    # Who should see this notification.
    recipient_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )

    # Who/what triggered it (e.g. the user who registered). Nullable for system events.
    actor_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )

    type = Column(Enum(NotificationType), nullable=False, default=NotificationType.SYSTEM)
    title = Column(String(255), nullable=False)
    message = Column(Text, nullable=True)

    # Arbitrary extra data (order_id, user_id, link, etc.) for the frontend to use.
    meta = Column(JSON, nullable=True, default=dict)

    is_read = Column(Boolean, nullable=False, default=False, index=True)
    is_broadcast = Column(Boolean, nullable=False, default=False, index=True)

    created_at = Column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    read_at = Column(DateTime(timezone=True), nullable=True)

    recipient = relationship("User", foreign_keys=[recipient_id])
    actor = relationship("User", foreign_keys=[actor_id])

    def __repr__(self):
        return f"<Notification id={self.id} type={self.type} read={self.is_read}>"








# """
# Notification model.

# ADAPT THIS IMPORT to wherever your declarative Base lives, e.g.:
#     from app.db.base_class import Base
# """

# import uuid
# import enum
# from datetime import datetime

# from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, Enum, JSON, Text
# from sqlalchemy.dialects.postgresql import UUID
# from sqlalchemy.orm import relationship

# # from app.db.base_class import Base  # <-- adjust path to your project
# from app.core.database import Base


# class NotificationType(str, enum.Enum):
#     USER_REGISTERED = "user_registered"
#     USER_LOGIN = "user_login"
#     ORDER_PLACED = "order_placed"
#     ORDER_FAILED = "order_failed"
#     PAYMENT_FAILED = "payment_failed"
#     SYSTEM = "system"
#     CUSTOM = "custom"


# class Notification(Base):
#     __tablename__ = "notifications"

#     id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

#     # Who should see this notification.
#     # NULL recipient_id == broadcast to ALL admins (e.g. "new user registered").
#     recipient_id = Column(
#         UUID(as_uuid=True),
#         ForeignKey("users.id", ondelete="CASCADE"),
#         nullable=True,
#         index=True,
#     )

#     # Who/what triggered it (e.g. the user who registered). Nullable for system events.
#     actor_id = Column(
#         UUID(as_uuid=True),
#         ForeignKey("users.id", ondelete="SET NULL"),
#         nullable=True,
#     )

#     type = Column(Enum(NotificationType), nullable=False, default=NotificationType.SYSTEM)
#     title = Column(String(255), nullable=False)
#     message = Column(Text, nullable=True)

#     # Arbitrary extra data (order_id, user_id, link, etc.) for the frontend to use.
#     meta = Column(JSON, nullable=True, default=dict)

#     is_read = Column(Boolean, nullable=False, default=False, index=True)
#     is_broadcast = Column(Boolean, nullable=False, default=False, index=True)

#     created_at = Column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
#     read_at = Column(DateTime(timezone=True), nullable=True)

#     recipient = relationship("User", foreign_keys=[recipient_id])
#     actor = relationship("User", foreign_keys=[actor_id])

#     def __repr__(self):
#         return f"<Notification id={self.id} type={self.type} read={self.is_read}>"