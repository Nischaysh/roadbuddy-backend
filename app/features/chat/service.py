from datetime import datetime
from bson import ObjectId
from fastapi import WebSocket
from ...features.auth.service import serialize_doc
from ...utils.fcm import send_push_notification


class ChatConnectionManager:
    def __init__(self):
        self.active_connections: dict[str, list[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, chat_id: str):
        await websocket.accept()
        if chat_id not in self.active_connections:
            self.active_connections[chat_id] = []
        self.active_connections[chat_id].append(websocket)

    def disconnect(self, websocket: WebSocket, chat_id: str):
        if chat_id in self.active_connections:
            try:
                self.active_connections[chat_id].remove(websocket)
            except ValueError:
                pass

    async def broadcast_to_room(self, chat_id: str, message: dict):
        if chat_id in self.active_connections:
            dead = []
            for ws in self.active_connections[chat_id]:
                try:
                    await ws.send_json(message)
                except Exception:
                    dead.append(ws)
            for ws in dead:
                self.disconnect(ws, chat_id)


chat_manager = ChatConnectionManager()


async def get_chat_list(db, user_id: str) -> list:
    chats = await db.chats.find({"participants": user_id}).sort("updated_at", -1).to_list(length=50)
    return [serialize_doc(c) for c in chats]


async def get_messages(db, chat_id: str, limit: int = 50) -> list:
    messages = await db.messages.find({"chat_id": chat_id}).sort("created_at", -1).limit(limit).to_list(length=limit)
    return [serialize_doc(m) for m in reversed(messages)]


async def send_message(db, sender_id: str, data: dict) -> dict:
    # Verify sender is participant
    chat = await db.chats.find_one({"_id": ObjectId(data["chat_id"])})
    if not chat or sender_id not in chat["participants"]:
        raise Exception("Not a participant of this chat")

    msg_doc = {
        "chat_id": data["chat_id"],
        "sender_id": sender_id,
        "receiver_id": data["receiver_id"],
        "message": data["message"],
        "message_type": data["message_type"],
        "created_at": datetime.utcnow(),
        "is_read": False,
    }
    result = await db.messages.insert_one(msg_doc)
    msg_id = str(result.inserted_id)

    # Update chat last message
    await db.chats.update_one(
        {"_id": ObjectId(data["chat_id"])},
        {"$set": {"last_message": data["message"], "updated_at": datetime.utcnow()}},
    )

    saved_msg = serialize_doc(await db.messages.find_one({"_id": ObjectId(msg_id)}))

    # Save in-app notification in DB
    await db.notifications.insert_one({
        "user_id": data["receiver_id"],
        "title": "💬 New Message",
        "body": data["message"][:100],
        "type": "NEW_MESSAGE",
        "is_read": False,
        "created_at": datetime.utcnow(),
    })

    # Broadcast via WebSocket
    await chat_manager.broadcast_to_room(data["chat_id"], saved_msg)

    # Send FCM to receiver
    receiver_collection = "users" if data.get("receiver_role") == "USER" else None
    for coll in ["users", "helpers"]:
        receiver = await db[coll].find_one({"_id": ObjectId(data["receiver_id"])})
        if receiver and receiver.get("fcm_token"):
            await send_push_notification(
                receiver["fcm_token"],
                title="💬 New Message",
                body=data["message"][:100],
                data={"chat_id": data["chat_id"], "type": "NEW_MESSAGE"},
            )
            break

    return saved_msg


async def get_or_create_chat(db, request_id: str) -> dict:
    chat = await db.chats.find_one({"request_id": request_id})
    if not chat:
        req = await db.help_requests.find_one({"_id": ObjectId(request_id)})
        if not req:
            raise Exception("Request not found")
        
        chat_doc = {
            "request_id": request_id,
            "participants": [req["user_id"], req.get("helper_id")],
            "last_message": None,
            "updated_at": datetime.utcnow(),
        }
        result = await db.chats.insert_one(chat_doc)
        chat = await db.chats.find_one({"_id": result.inserted_id})
        
    return serialize_doc(chat)
