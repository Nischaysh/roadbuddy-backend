import math
from datetime import datetime
from bson import ObjectId
from ...features.auth.service import serialize_doc


async def get_helper(db, helper_id: str) -> dict:
    helper = await db.helpers.find_one({"_id": ObjectId(helper_id)})
    if not helper:
        return None
    doc = serialize_doc(helper)
    doc.pop("password_hash", None)
    return doc


async def update_helper(db, helper_id: str, data: dict) -> dict:
    update_data = {k: v for k, v in data.items() if v is not None}
    update_data["updated_at"] = datetime.utcnow()
    await db.helpers.update_one({"_id": ObjectId(helper_id)}, {"$set": update_data})
    return await get_helper(db, helper_id)


async def toggle_availability(db, helper_id: str) -> dict:
    helper = await db.helpers.find_one({"_id": ObjectId(helper_id)})
    if not helper:
        return None
    new_status = not helper.get("is_available", True)
    await db.helpers.update_one(
        {"_id": ObjectId(helper_id)},
        {"$set": {"is_available": new_status, "updated_at": datetime.utcnow()}},
    )
    return await get_helper(db, helper_id)


def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate distance in km between two lat/lng points."""
    R = 6371
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


async def get_nearby_helpers(db, lat: float, lng: float, radius_km: float = 10) -> list:
    helpers = await db.helpers.find({"is_available": True}).to_list(length=100)
    nearby = []
    for h in helpers:
        loc = h.get("current_location", {})
        h_lat = loc.get("latitude", 0)
        h_lng = loc.get("longitude", 0)
        dist = haversine_distance(lat, lng, h_lat, h_lng)
        if dist <= radius_km:
            doc = serialize_doc(h)
            doc.pop("password_hash", None)
            doc["distance_km"] = round(dist, 2)
            nearby.append(doc)
    nearby.sort(key=lambda x: x["distance_km"])
    return nearby
