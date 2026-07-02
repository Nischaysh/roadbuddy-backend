from datetime import datetime
from bson import ObjectId
from fastapi import HTTPException, status
from ...features.auth.service import serialize_doc
from ...utils.fcm import send_push_notification


async def _generate_request_number(db) -> str:
    today = datetime.utcnow().strftime("%Y%m%d")
    count = await db.help_requests.count_documents({})
    return f"RB-{today}-{str(count + 1).zfill(4)}"


async def create_request(db, user_id: str, data: dict) -> dict:
    request_number = await _generate_request_number(db)
    doc = {
        "request_number": request_number,
        "user_id": user_id,
        "helper_id": None,
        "service_type": data["service_type"],
        "issue_description": data["issue_description"],
        "status": "PENDING",
        "latitude": data["latitude"],
        "longitude": data["longitude"],
        "address": data["address"],
        "created_at": datetime.utcnow(),
        "accepted_at": None,
        "completed_at": None,
    }
    result = await db.help_requests.insert_one(doc)
    request_id = str(result.inserted_id)

    # Notify available helpers
    helpers = await db.helpers.find({"is_available": True, "fcm_token": {"$ne": None}}).to_list(length=50)
    for helper in helpers:
        fcm_token = helper.get("fcm_token")
        if fcm_token:
            await send_push_notification(
                fcm_token,
                title="🆘 New Help Request",
                body=f"{data['service_type'].replace('_', ' ')} - {data['address'][:50]}",
                data={"request_id": request_id, "type": "NEW_REQUEST"},
            )
            # Store notification
            await db.notifications.insert_one({
                "user_id": str(helper["_id"]),
                "title": "New Help Request",
                "body": f"{data['service_type'].replace('_', ' ')} nearby",
                "type": "NEW_REQUEST",
                "is_read": False,
                "created_at": datetime.utcnow(),
            })

    return await get_request(db, request_id)


async def get_request(db, request_id: str) -> dict:
    req = await db.help_requests.find_one({"_id": ObjectId(request_id)})
    if not req:
        raise HTTPException(status_code=404, detail="Request not found")
    return serialize_doc(req)


async def get_my_requests(db, user_id: str, role: str) -> list:
    if role == "USER":
        query = {"user_id": user_id}
    else:
        query = {"helper_id": user_id}
    requests = await db.help_requests.find(query).sort("created_at", -1).to_list(length=100)
    return [serialize_doc(r) for r in requests]


async def get_pending_requests(db) -> list:
    requests = await db.help_requests.find({"status": "PENDING"}).sort("created_at", -1).to_list(length=50)
    return [serialize_doc(r) for r in requests]


async def _notify_user(db, user_id: str, title: str, body: str, request_id: str, notif_type: str):
    user = await db.users.find_one({"_id": ObjectId(user_id)})
    if user and user.get("fcm_token"):
        await send_push_notification(user["fcm_token"], title=title, body=body, data={"request_id": request_id, "type": notif_type})
    await db.notifications.insert_one({
        "user_id": user_id,
        "title": title,
        "body": body,
        "type": notif_type,
        "is_read": False,
        "created_at": datetime.utcnow(),
    })


async def accept_request(db, request_id: str, helper_id: str) -> dict:
    req = await db.help_requests.find_one({"_id": ObjectId(request_id)})
    if not req:
        raise HTTPException(status_code=404, detail="Request not found")
    if req["status"] != "PENDING":
        raise HTTPException(status_code=400, detail="Request is no longer pending")

    await db.help_requests.update_one(
        {"_id": ObjectId(request_id)},
        {"$set": {"status": "ACCEPTED", "helper_id": helper_id, "accepted_at": datetime.utcnow()}},
    )
    # Create chat room
    existing_chat = await db.chats.find_one({"request_id": request_id})
    if not existing_chat:
        await db.chats.insert_one({
            "request_id": request_id,
            "participants": [req["user_id"], helper_id],
            "last_message": None,
            "updated_at": datetime.utcnow(),
        })
    await _notify_user(db, req["user_id"], "✅ Helper Accepted", "A helper is on the way!", request_id, "REQUEST_ACCEPTED")
    return await get_request(db, request_id)


async def reject_request(db, request_id: str, helper_id: str):
    req = await db.help_requests.find_one({"_id": ObjectId(request_id)})
    if not req:
        raise HTTPException(status_code=404, detail="Request not found")
    # Just return - other helpers can still accept
    return {"message": "Request rejected"}


async def update_status(db, request_id: str, helper_id: str, new_status: str, user_notify: dict = None) -> dict:
    req = await db.help_requests.find_one({"_id": ObjectId(request_id)})
    if not req:
        raise HTTPException(status_code=404, detail="Request not found")
    if req.get("helper_id") != helper_id:
        raise HTTPException(status_code=403, detail="Not assigned to this request")

    update = {"status": new_status}
    if new_status == "COMPLETED":
        update["completed_at"] = datetime.utcnow()

    await db.help_requests.update_one({"_id": ObjectId(request_id)}, {"$set": update})

    if user_notify:
        await _notify_user(db, req["user_id"], user_notify["title"], user_notify["body"], request_id, user_notify["type"])
    return await get_request(db, request_id)


async def cancel_request(db, request_id: str, user_id: str, role: str) -> dict:
    req = await db.help_requests.find_one({"_id": ObjectId(request_id)})
    if not req:
        raise HTTPException(status_code=404, detail="Request not found")
    if role == "USER" and req["user_id"] != user_id:
        raise HTTPException(status_code=403, detail="Not your request")
    if req["status"] in ["COMPLETED", "CANCELLED"]:
        raise HTTPException(status_code=400, detail=f"Cannot cancel a {req['status'].lower()} request")

    await db.help_requests.update_one({"_id": ObjectId(request_id)}, {"$set": {"status": "CANCELLED"}})
    return await get_request(db, request_id)
