from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect
from ...database.mongo import get_database
from ...core.dependencies import get_current_user
from ...core.security import decode_token
from .schemas import SendMessageSchema
from . import service

router = APIRouter(tags=["Chat"])


@router.get("/chat/list")
async def get_chat_list(payload: dict = Depends(get_current_user), db=Depends(get_database)):
    return await service.get_chat_list(db, payload["user_id"])


@router.get("/chat/messages/{chat_id}")
async def get_messages(chat_id: str, payload: dict = Depends(get_current_user), db=Depends(get_database)):
    return await service.get_messages(db, chat_id)


@router.get("/chat/request/{request_id}")
async def get_or_create_chat(
    request_id: str,
    payload: dict = Depends(get_current_user),
    db=Depends(get_database),
):
    try:
        return await service.get_or_create_chat(db, request_id)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/chat/send")
async def send_message(
    data: SendMessageSchema,
    payload: dict = Depends(get_current_user),
    db=Depends(get_database),
):
    try:
        return await service.send_message(db, payload["user_id"], data.model_dump())
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.websocket("/ws/chat/{chat_id}")
async def websocket_chat(chat_id: str, websocket: WebSocket, token: str = None, db=Depends(get_database)):
    payload = decode_token(token) if token else None
    if not payload:
        await websocket.close(code=4001)
        return

    await service.chat_manager.connect(websocket, chat_id)
    try:
        while True:
            data = await websocket.receive_json()
            # Client sends: {receiver_id, message, message_type}
            data["chat_id"] = chat_id
            msg = await service.send_message(db, payload["user_id"], data)
    except WebSocketDisconnect:
        service.chat_manager.disconnect(websocket, chat_id)
    except Exception:
        service.chat_manager.disconnect(websocket, chat_id)
