from datetime import datetime
from bson import ObjectId
from fastapi import HTTPException, status
from ...core.security import get_password_hash, verify_password, create_access_token, create_refresh_token, decode_token
from .schemas import RegisterUserRequest, RegisterHelperRequest, LoginRequest


def serialize_doc(doc: dict) -> dict:
    """Convert MongoDB document to JSON-serializable dict."""
    if doc is None:
        return None
    result = {}
    for key, value in doc.items():
        if isinstance(value, ObjectId):
            result[key] = str(value)
        elif isinstance(value, datetime):
            result[key] = value.isoformat()
        elif isinstance(value, dict):
            result[key] = serialize_doc(value)
        elif isinstance(value, list):
            result[key] = [serialize_doc(v) if isinstance(v, dict) else str(v) if isinstance(v, ObjectId) else v for v in value]
        else:
            result[key] = value
    if "_id" in result:
        result["id"] = result.pop("_id")
    return result


async def register_user(db, data: RegisterUserRequest) -> dict:
    existing = await db.users.find_one({"email": data.email})
    if existing:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already registered")

    user_doc = {
        "full_name": data.full_name,
        "email": data.email,
        "phone": data.phone,
        "password_hash": get_password_hash(data.password),
        "profile_image": None,
        "role": "USER",
        "fcm_token": None,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    }
    result = await db.users.insert_one(user_doc)
    user_id = str(result.inserted_id)

    access_token = create_access_token({"user_id": user_id, "role": "USER"})
    refresh_token = create_refresh_token({"user_id": user_id, "role": "USER"})
    return {"access_token": access_token, "refresh_token": refresh_token, "role": "USER", "user_id": user_id}


async def register_helper(db, data: RegisterHelperRequest) -> dict:
    existing = await db.helpers.find_one({"email": data.email})
    if existing:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already registered")

    helper_doc = {
        "full_name": data.full_name,
        "email": data.email,
        "phone": data.phone,
        "password_hash": get_password_hash(data.password),
        "profile_image": None,
        "role": "HELPER",
        "is_available": True,
        "vehicle_type": data.vehicle_type,
        "expertise": data.expertise,
        "current_location": {"latitude": 0.0, "longitude": 0.0},
        "average_rating": 0.0,
        "total_jobs": 0,
        "fcm_token": None,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    }
    result = await db.helpers.insert_one(helper_doc)
    helper_id = str(result.inserted_id)

    access_token = create_access_token({"user_id": helper_id, "role": "HELPER"})
    refresh_token = create_refresh_token({"user_id": helper_id, "role": "HELPER"})
    return {"access_token": access_token, "refresh_token": refresh_token, "role": "HELPER", "user_id": helper_id}


async def login(db, data: LoginRequest) -> dict:
    # Try users first, then helpers
    user = await db.users.find_one({"email": data.email})
    role = "USER"
    collection = "users"

    if not user:
        user = await db.helpers.find_one({"email": data.email})
        role = "HELPER"
        collection = "helpers"

    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")

    if not verify_password(data.password, user["password_hash"]):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")

    user_id = str(user["_id"])
    access_token = create_access_token({"user_id": user_id, "role": role})
    refresh_token = create_refresh_token({"user_id": user_id, "role": role})
    return {"access_token": access_token, "refresh_token": refresh_token, "role": role, "user_id": user_id}


async def refresh_tokens(db, refresh_token: str) -> dict:
    payload = decode_token(refresh_token)
    if not payload:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token")

    user_id = payload.get("user_id")
    role = payload.get("role")

    access_token = create_access_token({"user_id": user_id, "role": role})
    new_refresh = create_refresh_token({"user_id": user_id, "role": role})
    return {"access_token": access_token, "refresh_token": new_refresh, "role": role, "user_id": user_id}


async def change_password(db, user_id: str, role: str, old_password: str, new_password: str):
    collection = "users" if role == "USER" else "helpers"
    user = await db[collection].find_one({"_id": ObjectId(user_id)})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if not verify_password(old_password, user["password_hash"]):
        raise HTTPException(status_code=400, detail="Old password is incorrect")
    await db[collection].update_one(
        {"_id": ObjectId(user_id)},
        {"$set": {"password_hash": get_password_hash(new_password), "updated_at": datetime.utcnow()}},
    )


async def update_fcm_token(db, user_id: str, role: str, fcm_token: str):
    collection = "users" if role == "USER" else "helpers"
    await db[collection].update_one(
        {"_id": ObjectId(user_id)},
        {"$set": {"fcm_token": fcm_token, "updated_at": datetime.utcnow()}},
    )
