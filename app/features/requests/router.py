from fastapi import APIRouter, Depends, HTTPException
from ...database.mongo import get_database
from ...core.dependencies import get_current_user, require_user, require_helper
from .schemas import CreateRequestSchema
from . import service

router = APIRouter(prefix="/requests", tags=["Requests"])


@router.post("/create", status_code=201)
async def create_request(
    data: CreateRequestSchema,
    payload: dict = Depends(require_user),
    db=Depends(get_database),
):
    return await service.create_request(db, payload["user_id"], data.model_dump())


@router.get("/my")
async def get_my_requests(payload: dict = Depends(get_current_user), db=Depends(get_database)):
    return await service.get_my_requests(db, payload["user_id"], payload["role"])


@router.get("/pending")
async def get_pending_requests(payload: dict = Depends(require_helper), db=Depends(get_database)):
    return await service.get_pending_requests(db)


@router.get("/{request_id}")
async def get_request(request_id: str, payload: dict = Depends(get_current_user), db=Depends(get_database)):
    return await service.get_request(db, request_id)


@router.put("/{request_id}/accept")
async def accept_request(request_id: str, payload: dict = Depends(require_helper), db=Depends(get_database)):
    return await service.accept_request(db, request_id, payload["user_id"])


@router.put("/{request_id}/reject")
async def reject_request(request_id: str, payload: dict = Depends(require_helper), db=Depends(get_database)):
    return await service.reject_request(db, request_id, payload["user_id"])


@router.put("/{request_id}/arrived")
async def mark_arrived(request_id: str, payload: dict = Depends(require_helper), db=Depends(get_database)):
    return await service.update_status(
        db, request_id, payload["user_id"], "ARRIVED",
        {"title": "📍 Helper Arrived", "body": "Your helper has arrived at your location!", "type": "HELPER_ARRIVED"}
    )


@router.put("/{request_id}/start")
async def start_request(request_id: str, payload: dict = Depends(require_helper), db=Depends(get_database)):
    return await service.update_status(db, request_id, payload["user_id"], "IN_PROGRESS")


@router.put("/{request_id}/complete")
async def complete_request(request_id: str, payload: dict = Depends(require_helper), db=Depends(get_database)):
    result = await service.update_status(
        db, request_id, payload["user_id"], "COMPLETED",
        {"title": "✅ Job Completed", "body": "Your request has been completed. Please rate your helper!", "type": "JOB_COMPLETED"}
    )
    # Increment total jobs for helper
    from bson import ObjectId
    await db.helpers.update_one({"_id": ObjectId(payload["user_id"])}, {"$inc": {"total_jobs": 1}})
    return result


@router.put("/{request_id}/cancel")
async def cancel_request(request_id: str, payload: dict = Depends(get_current_user), db=Depends(get_database)):
    return await service.cancel_request(db, request_id, payload["user_id"], payload["role"])
