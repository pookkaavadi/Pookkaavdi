from datetime import datetime, timezone
from pymongo import ASCENDING, DESCENDING
from pymongo import AsyncMongoClient

client = None
db = None

async def connect(uri: str, db_name: str):
    global client, db
    client = AsyncMongoClient(uri, serverSelectionTimeoutMS=10000)
    await client.admin.command("ping")
    db = client[db_name]
    await ensure_indexes()
    return db

async def ensure_indexes():
    await db.users.create_index("telegram_id", unique=True)
    await db.videos.create_index([("title", "text"), ("tags", "text"), ("category", "text")])
    await db.videos.create_index([("created_at", DESCENDING)])
    await db.videos.create_index([("views", DESCENDING)])
    await db.videos.create_index("file_unique_id", unique=True, sparse=True)
    await db.categories.create_index("name", unique=True)
    await db.payments.create_index("telegram_payment_charge_id", unique=True)
    await db.payments.create_index("user_id")
    await db.subscriptions.create_index([("user_id", ASCENDING), ("expires_at", DESCENDING)])
    await db.usage_logs.create_index([("user_id", ASCENDING), ("created_at", DESCENDING)])
    await db.admin_logs.create_index("created_at")
    await db.broadcast_logs.create_index("created_at")

def utcnow():
    return datetime.now(timezone.utc)

async def close():
    if client:
        await client.close()
