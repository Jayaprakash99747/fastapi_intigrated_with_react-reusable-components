"""
Notification service layer.

This is where you call INTO from your other routers/services
(auth router on register/login, orders router on new order, etc.)
so they don't need to know CRUD details.

If you have a WebSocket/SSE connection manager for real-time push,
plug it into `_push_realtime()` below.
"""

from typing import Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.curd import notifications as notification_crud  # <-- adjust path
from app.models.notifications import NotificationType  # <-- adjust path
from app.models.user import User  # <-- adjust path to your User model
from app.core.constants import UserRole


async def _get_admin_user_ids(db: AsyncSession) -> list[UUID]:
    """
    Fetch IDs of all admin users who should receive admin-facing notifications.
    Adjust the filter to match how you mark a user as admin
    (e.g. User.role == "admin" or User.is_admin.is_(True)).
    """
    query = select(User.id).where(User.role==UserRole.ADMIN)  # <-- adjust field name
    result = await db.execute(query)
    return [row[0] for row in result.all()]


async def _push_realtime(recipient_ids: list[UUID], payload: dict) -> None:
    """
    Optional hook for WebSocket/SSE push so the frontend updates live
    without waiting for a poll. No-op by default.

    Example if you have a connection manager:
        from app.core.ws_manager import ws_manager
        for rid in recipient_ids:
            await ws_manager.send_to_user(str(rid), payload)
    """
    return None


async def notify_admins(
    db: AsyncSession,
    *,
    type: NotificationType,
    title: str,
    message: Optional[str] = None,
    actor_id: Optional[UUID] = None,
    meta: Optional[dict] = None,
) -> None:
    """Send the same notification to every admin user."""
    admin_ids = await _get_admin_user_ids(db)
    if not admin_ids:
        return

    notifications = await notification_crud.bulk_create_notifications(
        db,
        recipient_ids=admin_ids,
        type=type,
        title=title,
        message=message,
        actor_id=actor_id,
        meta=meta,
    )

    await _push_realtime(
        admin_ids,
        {
            "event": "notification",
            "type": type.value,
            "title": title,
            "message": message,
            "meta": meta,
        },
    )
    return notifications


# ---------------------------------------------------------------------------
# Event-specific helpers — call these from your existing auth/order routers.
# ---------------------------------------------------------------------------

async def notify_admin_new_user_registered(db: AsyncSession, *, user: User) -> None:
    await notify_admins(
        db,
        type=NotificationType.USER_REGISTERED,
        title="New user registered",
        message=f"{user.email} just created an account.",
        actor_id=user.id,
        meta={"user_id": str(user.id), "email": user.email},
    )


async def notify_admin_user_login(db: AsyncSession, *, user: User) -> None:
    await notify_admins(
        db,
        type=NotificationType.USER_LOGIN,
        title="User login",
        message=f"{user.email} logged in.",
        actor_id=user.id,
        meta={"user_id": str(user.id), "email": user.email},
    )


async def notify_admin_new_order(
    db: AsyncSession, *, order_id: UUID, customer_email: str, amount: float
) -> None:
    await notify_admins(
        db,
        type=NotificationType.ORDER_PLACED,
        title="New order received",
        message=f"Order from {customer_email} for ${amount:.2f}",
        meta={"order_id": str(order_id), "amount": amount},
    )


async def notify_admin_payment_failed(
    db: AsyncSession, *, order_id: UUID, customer_email: str, reason: str
) -> None:
    await notify_admins(
        db,
        type=NotificationType.PAYMENT_FAILED,
        title="Payment failed",
        message=f"Payment failed for {customer_email}: {reason}",
        meta={"order_id": str(order_id), "reason": reason},
    )