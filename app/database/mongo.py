from motor.motor_asyncio import AsyncIOMotorClient
from ..core.config import settings

client: AsyncIOMotorClient = None


async def startup_db():
    global client
    client = AsyncIOMotorClient(settings.MONGODB_URL)


async def shutdown_db():
    global client
    if client:
        client.close()


async def get_database():
    return client[settings.DB_NAME]
