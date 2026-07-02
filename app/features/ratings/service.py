from datetime import datetime
from bson import ObjectId
from fastapi import HTTPException
from ...features.auth.service import serialize_doc


async def create_rating(db, user_id: str, data: dict) -> dict:
    existing = await db.ratings.find_one({"request_id": data["request_id"], "user_id": user_id})
    if existing:
        raise HTTPException(status_code=409, detail="Already rated this request")

    doc = {
        "request_id": data["request_id"],
        "user_id": user_id,
        "helper_id": data["helper_id"],
        "rating": data["rating"],
        "review": data.get("review"),
        "created_at": datetime.utcnow(),
    }
    await db.ratings.insert_one(doc)

    # Recalculate helper's average rating
    ratings = await db.ratings.find({"helper_id": data["helper_id"]}).to_list(length=1000)
    avg = sum(r["rating"] for r in ratings) / len(ratings) if ratings else 0
    await db.helpers.update_one(
        {"_id": ObjectId(data["helper_id"])},
        {"$set": {"average_rating": round(avg, 2)}},
    )
    return serialize_doc(doc)


async def get_helper_ratings(db, helper_id: str) -> list:
    ratings = await db.ratings.find({"helper_id": helper_id}).sort("created_at", -1).to_list(length=50)
    return [serialize_doc(r) for r in ratings]
