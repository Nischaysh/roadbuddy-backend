from datetime import datetime
from bson import ObjectId
from ...features.auth.service import serialize_doc


async def get_user(db, user_id: str) -> dict:
    user = await db.users.find_one({"_id": ObjectId(user_id)})
    if not user:
        return None
    doc = serialize_doc(user)
    doc.pop("password_hash", None)
    return doc


async def update_user(db, user_id: str, data: dict) -> dict:
    update_data = {k: v for k, v in data.items() if v is not None}
    update_data["updated_at"] = datetime.utcnow()
    await db.users.update_one({"_id": ObjectId(user_id)}, {"$set": update_data})
    return await get_user(db, user_id)
