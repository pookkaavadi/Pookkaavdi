from datetime import timedelta
import app.db as database
from app.db import utcnow

async def ensure_user(tg_user):
    now = utcnow()
    await database.db.users.update_one(
        {"telegram_id": tg_user.id},
        {"$set": {"username": tg_user.username, "first_name": tg_user.first_name, "updated_at": now},
         "$setOnInsert": {"telegram_id": tg_user.id, "created_at": now, "tier": "free",
                          "free_actions_used": 0, "is_blocked": False}},
        upsert=True,
    )
    return await database.db.users.find_one({"telegram_id": tg_user.id})

async def has_premium(user):
    if user.get("tier") in ("lifetime", "owner"):
        return True
    expiry = user.get("premium_until")
    return bool(expiry and expiry > utcnow())

async def can_use(user, limit):
    if user.get("is_blocked"):
        return False
    if await has_premium(user):
        return True
    return int(user.get("free_actions_used", 0)) < limit

async def record_action(user_id, action, update_key=None):
    # The unique update key prevents duplicate Telegram updates being charged twice.
    doc = {"user_id": user_id, "action": action, "created_at": utcnow()}
    if update_key:
        doc["update_key"] = str(update_key)
    try:
        await database.db.usage_logs.insert_one(doc)
    except Exception as exc:
        if "duplicate" in str(exc).lower():
            return False
        raise
    await database.db.users.update_one({"_id": user_id}, {"$inc": {"free_actions_used": 1}})
    return True

async def grant_access(telegram_id, days=None):
    user = await database.db.users.find_one({"telegram_id": telegram_id})
    if not user:
        return False
    if days is None:
        await database.db.users.update_one({"_id": user["_id"]}, {"$set": {"tier": "lifetime", "premium_until": None}})
    else:
        base = user.get("premium_until")
        now = utcnow()
        if not base or base < now:
            base = now
        await database.db.users.update_one({"_id": user["_id"]},
            {"$set": {"tier": "premium", "premium_until": base + timedelta(days=days)}})
    return True

async def revoke_access(telegram_id):
    return await database.db.users.update_one({"telegram_id": telegram_id},
        {"$set": {"tier": "free", "premium_until": None}})

async def remaining_actions(user, limit):
    return max(0, limit - int(user.get("free_actions_used", 0)))
