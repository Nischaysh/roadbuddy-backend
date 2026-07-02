import asyncio
import json
from unittest.mock import AsyncMock, MagicMock
from fastapi.testclient import TestClient
from bson import ObjectId

# ─────────────────────────────────────────────────────────────
# Set mock env variables before importing app modules
# ─────────────────────────────────────────────────────────────
import os
os.environ["MONGODB_URL"] = "mongodb://localhost:27017"
os.environ["DB_NAME"] = "roadbuddy-test"
os.environ["SECRET_KEY"] = "test-secret-key-1234567890-test-secret-key"

from app.main import app
from app.database.mongo import get_database

# ─────────────────────────────────────────────────────────────
# In-Memory Mock database mock collections
# ─────────────────────────────────────────────────────────────
class MockCollection:
    def __init__(self, data_list=None):
        self.data = data_list or []

    async def find_one(self, query):
        for item in self.data:
            match = True
            for k, v in query.items():
                if k == "_id" and isinstance(v, ObjectId):
                    if str(item.get("_id")) != str(v):
                        match = False
                elif item.get(k) != v:
                    match = False
            if match:
                return item
        return None

    async def insert_one(self, document):
        if "_id" not in document:
            document["_id"] = ObjectId()
        self.data.append(document)
        
        class InsertResult:
            inserted_id = document["_id"]
        return InsertResult()

    async def update_one(self, query, update):
        doc = await self.find_one(query)
        if doc and "$set" in update:
            for k, v in update["$set"].items():
                doc[k] = v
        
        class UpdateResult:
            modified_count = 1
        return UpdateResult()

    async def update_many(self, query, update):
        count = 0
        if "$set" in update:
            for item in self.data:
                match = True
                for k, v in query.items():
                    if item.get(k) != v:
                        match = False
                if match:
                    for k, v in update["$set"].items():
                        item[k] = v
                    count += 1
        class UpdateManyResult:
            modified_count = count
        return UpdateManyResult()

    def find(self, query=None):
        query = query or {}
        results = []
        for item in self.data:
            match = True
            for k, v in query.items():
                if item.get(k) != v:
                    match = False
            if match:
                results.append(item)
        
        class Cursor:
            def __init__(self, items):
                self.items = items
            def sort(self, *args, **kwargs):
                return self
            def limit(self, *args, **kwargs):
                return self
            async def to_list(self, length=100):
                return self.items[:length]
        return Cursor(results)

    async def count_documents(self, query):
        cursor = self.find(query)
        res = await cursor.to_list()
        return len(res)

class MockDatabase:
    def __init__(self):
        self.users = MockCollection()
        self.helpers = MockCollection()
        self.help_requests = MockCollection()
        self.chats = MockCollection()
        self.messages = MockCollection()
        self.notifications = MockCollection()
        self.ratings = MockCollection()

    def __getitem__(self, name):
        return getattr(self, name)

mock_db = MockDatabase()

# Override the database dependency in FastAPI
async def override_get_database():
    return mock_db

app.dependency_overrides[get_database] = override_get_database

client = TestClient(app)

def test_backend_api():
    print("\n🏁 STARTING API TESTING SYSTEM (In-Memory Mock Database)...")

    # 1. Test Health endpoint
    response = client.get("/health")
    assert response.status_code == 200
    print("✅ Health check passed.")

    # 2. Register User
    user_payload = {
        "full_name": "Lalit User",
        "email": "lalit.user@example.com",
        "phone": "9876543210",
        "password": "userpass123"
    }
    response = client.post("/auth/register-user", json=user_payload)
    assert response.status_code == 201
    user_data = response.json()
    assert "access_token" in user_data
    assert user_data["role"] == "USER"
    user_token = user_data["access_token"]
    print("✅ User Registration API passed.")

    # 3. Register Helper
    helper_payload = {
        "full_name": "Lalit Helper",
        "email": "lalit.helper@example.com",
        "phone": "9876543211",
        "password": "helperpass123",
        "vehicle_type": "Car",
        "expertise": ["Flat Tyre", "Towing"]
    }
    response = client.post("/auth/register-helper", json=helper_payload)
    assert response.status_code == 201
    helper_data = response.json()
    assert "access_token" in helper_data
    assert helper_data["role"] == "HELPER"
    helper_token = helper_data["access_token"]
    print("✅ Helper Registration API passed.")

    # 4. User Login
    login_payload = {
        "email": "lalit.user@example.com",
        "password": "userpass123"
    }
    response = client.post("/auth/login", json=login_payload)
    assert response.status_code == 200
    login_data = response.json()
    assert "access_token" in login_data
    print("✅ Login API passed.")

    # 5. Get User Profile (/users/me)
    headers = {"Authorization": f"Bearer {user_token}"}
    response = client.get("/users/me", headers=headers)
    assert response.status_code == 200
    assert response.json()["full_name"] == "Lalit User"
    print("✅ Get User Profile (/users/me) API passed.")

    # 6. Create Help Request
    req_payload = {
        "service_type": "FLAT_TYRE",
        "issue_description": "Front wheel flat tire",
        "latitude": 28.6139,
        "longitude": 77.2090,
        "address": "Connaught Place, New Delhi"
    }
    response = client.post("/requests/create", json=req_payload, headers=headers)
    assert response.status_code == 201
    request_data = response.json()
    assert request_data["status"] == "PENDING"
    request_id = request_data["id"]
    print("✅ Create Help Request API passed.")

    # 7. Helper Accept Request
    helper_headers = {"Authorization": f"Bearer {helper_token}"}
    response = client.put(f"/requests/{request_id}/accept", headers=helper_headers)
    assert response.status_code == 200
    accepted_data = response.json()
    assert accepted_data["status"] == "ACCEPTED"
    assert accepted_data["helper_id"] == helper_data["user_id"]
    print("✅ Accept Request API passed.")

    # 8. Helper Mark Arrived
    response = client.put(f"/requests/{request_id}/arrived", headers=helper_headers)
    assert response.status_code == 200
    assert response.json()["status"] == "ARRIVED"
    print("✅ Mark Arrived Request API passed.")

    # 9. Helper Start Request
    response = client.put(f"/requests/{request_id}/start", headers=helper_headers)
    assert response.status_code == 200
    assert response.json()["status"] == "IN_PROGRESS"
    print("✅ Start Request API passed.")

    # 10. Helper Complete Request
    response = client.put(f"/requests/{request_id}/complete", headers=helper_headers)
    assert response.status_code == 200
    assert response.json()["status"] == "COMPLETED"
    print("✅ Complete Request API passed.")

    print("\n🎉 ALL 10 API INTEGRATION TESTS PASSED SUCCESSFULLY! 🚀")

if __name__ == "__main__":
    test_backend_api()
