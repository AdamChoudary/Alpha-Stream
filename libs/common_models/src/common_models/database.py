from motor.motor_asyncio import AsyncIOMotorClient
from common_models.config import settings

# Singleton MongoDB client
_client: AsyncIOMotorClient = None

def get_db_client() -> AsyncIOMotorClient:
    global _client
    if _client is None:
        _client = AsyncIOMotorClient(settings.mongo_uri)
    return _client

def get_db():
    return get_db_client()[settings.mongo_db_name]

async def close_db():
    global _client
    if _client:
        _client.close()
        _client = None
