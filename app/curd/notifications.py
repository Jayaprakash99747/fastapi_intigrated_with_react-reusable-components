"""
CRUD operations for notifications.

Assumes an ASYNC SQLAlchemy session (AsyncSession). If your project uses
sync sessions instead, drop the `async`/`await` keywords and swap
`AsyncSession` for `Session`.
"""

from datetime import datetime
from typing import Optional, Sequence
from uuid import UUID

from sqlalchemy import select, update, func, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.notifications import Notification, NotificationType  # <-- adjust path
from app.schemas.notifications import NotificationCreate  # <-- adjust path


async def create_notification(
    db: AsyncSession,
    *,
    recipient_id: UUID,
    type: NotificationType,
    title: str,
    message: Optional[str] = None,
    actor_id: Optional[UUID] = None,
    meta: Optional[dict] = None,
    commit: bool = True,
) -> Notification:
    notification = Notification(
        recipient_id=recipient_id,
        actor_id=actor_id,
        type=type,
        title=title,
        message=message,
        meta=meta or {},
    )
    db.add(notification)
    if commit:
        await db.commit()
        await db.refresh(notification)
    return notification


async def bulk_create_notifications(
    db: AsyncSession,
    *,
    recipient_ids: Sequence[UUID],
    type: NotificationType,
    title: str,
    message: Optional[str] = None,
    actor_id: Optional[UUID] = None,
    meta: Optional[dict] = None,
) -> list[Notification]:
    """Fan out the same notification to many recipients (e.g. all admins)."""
    notifications = [
        Notification(
            recipient_id=rid,
            actor_id=actor_id,
            type=type,
            title=title,
            message=message,
            meta=meta or {},
            is_broadcast=True,
        )
        for rid in recipient_ids
    ]
    db.add_all(notifications)
    await db.commit()
    for n in notifications:
        await db.refresh(n)
    return notifications


async def get_notifications_for_user(
    db: AsyncSession,
    *,
    user_id: UUID,
    page: int = 1,
    page_size: int = 20,
    unread_only: bool = False,
) -> tuple[list[Notification], int]:
    filters = [Notification.recipient_id == user_id]
    if unread_only:
        filters.append(Notification.is_read.is_(False))

    base_query = select(Notification).where(and_(*filters))

    count_query = select(func.count()).select_from(Notification).where(and_(*filters))
    total = (await db.execute(count_query)).scalar_one()

    query = (
        base_query.order_by(Notification.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    result = await db.execute(query)
    items = result.scalars().all()
    return items, total


async def get_unread_count(db: AsyncSession, *, user_id: UUID) -> int:
    query = select(func.count()).select_from(Notification).where(
        and_(Notification.recipient_id == user_id, Notification.is_read.is_(False))
    )
    return (await db.execute(query)).scalar_one()


async def get_notification_by_id(
    db: AsyncSession, *, notification_id: UUID, user_id: UUID
) -> Optional[Notification]:
    query = select(Notification).where(
        and_(Notification.id == notification_id, Notification.recipient_id == user_id)
    )
    result = await db.execute(query)
    return result.scalar_one_or_none()


async def mark_as_read(
    db: AsyncSession, *, notification_id: UUID, user_id: UUID
) -> Optional[Notification]:
    notification = await get_notification_by_id(
        db, notification_id=notification_id, user_id=user_id
    )
    if not notification:
        return None
    if not notification.is_read:
        notification.is_read = True
        notification.read_at = datetime.utcnow()
        await db.commit()
        await db.refresh(notification)
    return notification


async def mark_all_as_read(db: AsyncSession, *, user_id: UUID) -> int:
    query = (
        update(Notification)
        .where(and_(Notification.recipient_id == user_id, Notification.is_read.is_(False)))
        .values(is_read=True, read_at=datetime.utcnow())
    )
    result = await db.execute(query)
    await db.commit()
    return result.rowcount


async def delete_notification(
    db: AsyncSession, *, notification_id: UUID, user_id: UUID
) -> bool:
    notification = await get_notification_by_id(
        db, notification_id=notification_id, user_id=user_id
    )
    if not notification:
        return False
    await db.delete(notification)
    await db.commit()
    return True