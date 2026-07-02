from fastapi import APIRouter, Depends, HTTPException
from ...database.mongo import get_database
from ...core.dependencies import get_current_user, require_user
from .schemas import UpdateUserRequest
from . import service

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("/me")
async def get_me(payload: dict = Depends(require_user), db=Depends(get_database)):
    user = await service.get_user(db, payload["user_id"])
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.put("/update")
async def update_user(
    data: UpdateUserRequest,
    payload: dict = Depends(require_user),
    db=Depends(get_database),
):
    return await service.update_user(db, payload["user_id"], data.model_dump())
