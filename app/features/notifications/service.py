from datetime import datetime
from bson import ObjectId
from ...features.auth.service import serialize_doc


async def get_notifications(db, user_id: str) -> list:
    notifs = await db.notifications.find({"user_id": user_id}).sort("created_at", -1).to_list(length=50)
    return [serialize_doc(n) for n in notifs]


async def mark_read(db, notification_id: str, user_id: str):
    await db.notifications.update_one(
        {"_id": ObjectId(notification_id), "user_id": user_id},
        {"$set": {"is_read": True}},
    )


async def mark_all_read(db, user_id: str):
    await db.notifications.update_many(
        {"user_id": user_id, "is_read": False},
        {"$set": {"is_read": True}},
    )
