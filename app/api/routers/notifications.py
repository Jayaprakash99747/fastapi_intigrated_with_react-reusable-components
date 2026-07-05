"""
Notification endpoints.

Assumes you already have:
  - `get_db` async DB session dependency
  - `get_current_admin_user` dependency returning the logged-in admin User

Adjust import paths to match your project layout.
"""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_db,get_admin_user # <-- adjust path
from app.models.user import User  # <-- adjust path
from app.curd import notifications as notification_crud  # <-- adjust path

from app.schemas.notifications import (
    NotificationListResponse,
    NotificationOut,
    MarkReadResponse,
    UnreadCountResponse,
)

router = APIRouter(prefix="/notifications", tags=["notifications"])


@router.get("", response_model=NotificationListResponse)
async def list_notifications(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    unread_only: bool = Query(False),
    db: AsyncSession = Depends(get_db),
    current_admin: User = Depends(get_admin_user),
):
    items, total = await notification_crud.get_notifications_for_user(
        db, user_id=current_admin.id, page=page, page_size=page_size, unread_only=unread_only
    )
    unread_count = await notification_crud.get_unread_count(db, user_id=current_admin.id)

    return NotificationListResponse(
        items=[NotificationOut.model_validate(n) for n in items],
        total=total,
        unread_count=unread_count,
        page=page,
        page_size=page_size,
    )


@router.get("/unread-count", response_model=UnreadCountResponse)
async def unread_count(
    db: AsyncSession = Depends(get_db),
    current_admin: User = Depends(get_admin_user),
):
    count = await notification_crud.get_unread_count(db, user_id=current_admin.id)
    return UnreadCountResponse(unread_count=count)


@router.patch("/{notification_id}/read", response_model=MarkReadResponse)
async def mark_notification_read(
    notification_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_admin: User = Depends(get_admin_user),
):
    notification = await notification_crud.mark_as_read(
        db, notification_id=notification_id, user_id=current_admin.id
    )
    if not notification:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Notification not found")
    return MarkReadResponse(
        id=notification.id, is_read=notification.is_read, read_at=notification.read_at
    )


@router.patch("/read-all")
async def mark_all_notifications_read(
    db: AsyncSession = Depends(get_db),
    current_admin: User = Depends(get_admin_user),
):
    updated_count = await notification_crud.mark_all_as_read(db, user_id=current_admin.id)
    return {"updated": updated_count}


@router.delete("/{notification_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_notification(
    notification_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_admin: User = Depends(get_admin_user),
):
    deleted = await notification_crud.delete_notification(
        db, notification_id=notification_id, user_id=current_admin.id
    )
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Notification not found")
    return None








# """
# Notification endpoints.

# Assumes you already have:
#   - `get_db` async DB session dependency
#   - `get_current_admin_user` dependency returning the logged-in admin User

# Adjust import paths to match your project layout.
# """

# from uuid import UUID

# from fastapi import APIRouter, Depends, HTTPException, Query, status
# from sqlalchemy.ext.asyncio import AsyncSession

# from app.api.deps import get_db, get_current_admin_user  # <-- adjust path
# from app.models.user import User  # <-- adjust path
# from app.crud import notification as notification_crud  # <-- adjust path
# from app.schemas.notification import (
#     NotificationListResponse,
#     NotificationOut,
#     MarkReadResponse,
#     UnreadCountResponse,
# )

# router = APIRouter(prefix="/notifications", tags=["notifications"])


# @router.get("", response_model=NotificationListResponse)
# async def list_notifications(
#     page: int = Query(1, ge=1),
#     page_size: int = Query(20, ge=1, le=100),
#     unread_only: bool = Query(False),
#     db: AsyncSession = Depends(get_db),
#     current_admin: User = Depends(get_current_admin_user),
# ):
#     items, total = await notification_crud.get_notifications_for_user(
#         db, user_id=current_admin.id, page=page, page_size=page_size, unread_only=unread_only
#     )
#     unread_count = await notification_crud.get_unread_count(db, user_id=current_admin.id)

#     return NotificationListResponse(
#         items=[NotificationOut.model_validate(n) for n in items],
#         total=total,
#         unread_count=unread_count,
#         page=page,
#         page_size=page_size,
#     )


# @router.get("/unread-count", response_model=UnreadCountResponse)
# async def unread_count(
#     db: AsyncSession = Depends(get_db),
#     current_admin: User = Depends(get_current_admin_user),
# ):
#     count = await notification_crud.get_unread_count(db, user_id=current_admin.id)
#     return UnreadCountResponse(unread_count=count)


# @router.patch("/{notification_id}/read", response_model=MarkReadResponse)
# async def mark_notification_read(
#     notification_id: UUID,
#     db: AsyncSession = Depends(get_db),
#     current_admin: User = Depends(get_current_admin_user),
# ):
#     notification = await notification_crud.mark_as_read(
#         db, notification_id=notification_id, user_id=current_admin.id
#     )
#     if not notification:
#         raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Notification not found")
#     return MarkReadResponse(
#         id=notification.id, is_read=notification.is_read, read_at=notification.read_at
#     )


# @router.patch("/read-all")
# async def mark_all_notifications_read(
#     db: AsyncSession = Depends(get_db),
#     current_admin: User = Depends(get_current_admin_user),
# ):
#     updated_count = await notification_crud.mark_all_as_read(db, user_id=current_admin.id)
#     return {"updated": updated_count}


# @router.delete("/{notification_id}", status_code=status.HTTP_204_NO_CONTENT)
# async def delete_notification(
#     notification_id: UUID,
#     db: AsyncSession = Depends(get_db),
#     current_admin: User = Depends(get_current_admin_user),
# ):
#     deleted = await notification_crud.delete_notification(
#         db, notification_id=notification_id, user_id=current_admin.id
#     )
#     if not deleted:
#         raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Notification not found")
#     return None