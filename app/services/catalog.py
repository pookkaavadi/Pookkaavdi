import app.db as database
from app.db import utcnow

PAGE_SIZE = 5

async def add_video(file_id, file_unique_id, title, category="", tags=None, uploader_id=None):
    doc = {
        "file_id": file_id, "file_unique_id": file_unique_id, "title": title.strip(),
        "category": category.strip() or "Uncategorized", "tags": tags or [],
        "views": 0, "created_at": utcnow(), "uploader_id": uploader_id,
    }
    result = await database.db.videos.update_one(
        {"file_unique_id": file_unique_id},
        {"$setOnInsert": doc}, upsert=True
    )
    return result.upserted_id is not None

async def search_videos(query, page=0):
    cursor = database.db.videos.find({"$text": {"$search": query}}).sort("created_at", -1).skip(page * PAGE_SIZE).limit(PAGE_SIZE)
    return await cursor.to_list(length=PAGE_SIZE)

async def list_videos(mode="latest", page=0, category=None):
    filt = {"category": category} if category else {}
    sort = [("views", -1)] if mode == "popular" else [("created_at", -1)]
    cursor = database.db.videos.find(filt).sort(sort).skip(page * PAGE_SIZE).limit(PAGE_SIZE)
    return await cursor.to_list(length=PAGE_SIZE)

async def categories():
    return await database.db.categories.find().sort("name", 1).to_list(length=100)

async def add_category(name):
    await database.db.categories.update_one({"name": name}, {"$setOnInsert": {"name": name}}, upsert=True)

async def increment_views(video_id):
    await database.db.videos.update_one({"_id": video_id}, {"$inc": {"views": 1}})
