from fastapi import APIRouter, Depends
from ...database.mongo import get_database
from ...core.dependencies import get_current_user
from . import service

router = APIRouter(prefix="/notifications", tags=["Notifications"])


@router.get("")
async def get_notifications(payload: dict = Depends(get_current_user), db=Depends(get_database)):
    return await service.get_notifications(db, payload["user_id"])


@router.put("/read/{notification_id}")
async def mark_read(notification_id: str, payload: dict = Depends(get_current_user), db=Depends(get_database)):
    await service.mark_read(db, notification_id, payload["user_id"])
    return {"message": "Marked as read"}


@router.put("/read-all")
async def mark_all_read(payload: dict = Depends(get_current_user), db=Depends(get_database)):
    await service.mark_all_read(db, payload["user_id"])
    return {"message": "All marked as read"}
