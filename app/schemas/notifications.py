# """
# Pydantic v2 schemas for the notification module.
# """

# from datetime import datetime
# from typing import Optional, Any, List
# from uuid import UUID
# from pydantic import BaseModel, ConfigDict

# from app.models.notifications import NotificationType  # <-- adjust path


# class NotificationBase(BaseModel):
#     type: NotificationType
#     title: str
#     message: Optional[str] = None
#     meta: Optional[dict[str, Any]] = None


# class NotificationCreate(NotificationBase):
#     """Used internally by services when creating a notification for one recipient."""
#     recipient_id: UUID
#     actor_id: Optional[UUID] = None


# class NotificationOut(NotificationBase):
#     model_config = ConfigDict(from_attributes=True)

#     id: UUID
#     recipient_id: Optional[UUID]
#     actor_id: Optional[UUID]
#     is_read: bool
#     created_at: datetime
#     read_at: Optional[datetime] = None


# class NotificationListResponse(BaseModel):
#     items: List[NotificationOut]
#     total: int
#     unread_count: int
#     page: int
#     page_size: int


# class MarkReadResponse(BaseModel):
#     id: UUID
#     is_read: bool
#     read_at: Optional[datetime]


# class UnreadCountResponse(BaseModel):
#     unread_count: int


"""
Pydantic v2 schemas for the notification module.
"""

from datetime import datetime
from typing import Optional, Any, List
from pydantic import BaseModel, ConfigDict

from app.models.notifications import NotificationType  # <-- adjust path


class NotificationBase(BaseModel):
    type: NotificationType
    title: str
    message: Optional[str] = None
    meta: Optional[dict[str, Any]] = None


class NotificationCreate(NotificationBase):
    """Used internally by services when creating a notification for one recipient."""
    recipient_id: int
    actor_id: Optional[int] = None


class NotificationOut(NotificationBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    recipient_id: Optional[int]
    actor_id: Optional[int]
    is_read: bool
    created_at: datetime
    read_at: Optional[datetime] = None


class NotificationListResponse(BaseModel):
    items: List[NotificationOut]
    total: int
    unread_count: int
    page: int
    page_size: int


class MarkReadResponse(BaseModel):
    id: int
    is_read: bool
    read_at: Optional[datetime]


class UnreadCountResponse(BaseModel):
    unread_count: int