from fastapi import APIRouter, Depends, HTTPException, Query
from ...database.mongo import get_database
from ...core.dependencies import get_current_user, require_helper
from .schemas import UpdateHelperRequest
from . import service

router = APIRouter(prefix="/helpers", tags=["Helpers"])


@router.get("/me")
async def get_me(payload: dict = Depends(require_helper), db=Depends(get_database)):
    helper = await service.get_helper(db, payload["user_id"])
    if not helper:
        raise HTTPException(status_code=404, detail="Helper not found")
    return helper


@router.put("/update")
async def update_helper(
    data: UpdateHelperRequest,
    payload: dict = Depends(require_helper),
    db=Depends(get_database),
):
    return await service.update_helper(db, payload["user_id"], data.model_dump())


@router.put("/toggle-availability")
async def toggle_availability(
    payload: dict = Depends(require_helper),
    db=Depends(get_database),
):
    return await service.toggle_availability(db, payload["user_id"])


@router.get("/nearby")
async def get_nearby_helpers(
    lat: float = Query(...),
    lng: float = Query(...),
    radius_km: float = Query(default=10.0),
    payload: dict = Depends(get_current_user),
    db=Depends(get_database),
):
    return await service.get_nearby_helpers(db, lat, lng, radius_km)
