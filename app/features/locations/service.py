from datetime import datetime
from bson import ObjectId
from fastapi import WebSocket
from ...features.auth.service import serialize_doc


class LocationConnectionManager:
    def __init__(self):
        self.active_connections: dict[str, list[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, request_id: str):
        await websocket.accept()
        if request_id not in self.active_connections:
            self.active_connections[request_id] = []
        self.active_connections[request_id].append(websocket)

    def disconnect(self, websocket: WebSocket, request_id: str):
        if request_id in self.active_connections:
            try:
                self.active_connections[request_id].remove(websocket)
            except ValueError:
                pass

    async def broadcast_location(self, request_id: str, data: dict):
        if request_id in self.active_connections:
            dead = []
            for ws in self.active_connections[request_id]:
                try:
                    await ws.send_json(data)
                except Exception:
                    dead.append(ws)
            for ws in dead:
                self.disconnect(ws, request_id)


location_manager = LocationConnectionManager()


async def update_location(db, helper_id: str, request_id: str, lat: float, lng: float) -> dict:
    doc = {
        "helper_id": helper_id,
        "request_id": request_id,
        "latitude": lat,
        "longitude": lng,
        "timestamp": datetime.utcnow(),
    }
    await db.locations.insert_one(doc)

    # Also update helper's current_location
    await db.helpers.update_one(
        {"_id": ObjectId(helper_id)},
        {"$set": {"current_location": {"latitude": lat, "longitude": lng}}},
    )

    location_data = {
        "helper_id": helper_id,
        "request_id": request_id,
        "latitude": lat,
        "longitude": lng,
        "timestamp": doc["timestamp"].isoformat(),
    }
    await location_manager.broadcast_location(request_id, location_data)
    return location_data


async def get_latest_location(db, request_id: str) -> dict:
    loc = await db.locations.find_one(
        {"request_id": request_id},
        sort=[("timestamp", -1)],
    )
    if not loc:
        return None
    return serialize_doc(loc)
