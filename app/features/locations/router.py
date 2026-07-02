from fastapi import APIRouter, Depends, WebSocket, WebSocketDisconnect
from ...database.mongo import get_database
from ...core.dependencies import get_current_user, require_helper
from ...core.security import decode_token
from .schemas import LocationUpdateSchema
from . import service

router = APIRouter(tags=["Location"])


@router.post("/location/update")
async def update_location(
    data: LocationUpdateSchema,
    payload: dict = Depends(require_helper),
    db=Depends(get_database),
):
    return await service.update_location(db, payload["user_id"], data.request_id, data.latitude, data.longitude)


@router.get("/location/request/{request_id}")
async def get_location(request_id: str, payload: dict = Depends(get_current_user), db=Depends(get_database)):
    return await service.get_latest_location(db, request_id)


@router.websocket("/ws/location/{request_id}")
async def websocket_location(request_id: str, websocket: WebSocket, token: str = None, db=Depends(get_database)):
    payload = decode_token(token) if token else None
    if not payload:
        await websocket.close(code=4001)
        return

    await service.location_manager.connect(websocket, request_id)
    try:
        while True:
            data = await websocket.receive_json()
            # Helpers send: {latitude, longitude}
            if payload.get("role") == "HELPER":
                await service.update_location(
                    db, payload["user_id"], request_id,
                    data.get("latitude", 0), data.get("longitude", 0)
                )
    except WebSocketDisconnect:
        service.location_manager.disconnect(websocket, request_id)
    except Exception:
        service.location_manager.disconnect(websocket, request_id)
