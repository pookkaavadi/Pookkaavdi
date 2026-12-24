from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message
from app.config import settings
import app.db as database
from app.db import utcnow
from app.services.users import grant_access, revoke_access
from app.services.catalog import add_video

router = Router()

def is_admin(message):
    return message.from_user and message.from_user.id == settings.admin_telegram_id

@router.message(Command("start"))
async def start(message: Message):
    if not is_admin(message):
        return
    await message.answer("Kallavedi Admin Bot\nവീഡിയോ അയച്ച് upload ചെയ്യാം.\n/stats /users /videos /grant /revoke /broadcast")

@router.message(Command("stats"))
async def stats(message: Message):
    if not is_admin(message): return
    users = await database.db.users.count_documents({})
    videos = await database.db.videos.count_documents({})
    payments = await database.db.payments.count_documents({})
    await message.answer(f"Users: {users}\nVideos: {videos}\nPayments: {payments}")

@router.message(Command("users"))
async def users(message: Message):
    if not is_admin(message): return
    count = await database.db.users.count_documents({})
    await message.answer(f"Registered users: {count}")

@router.message(Command("videos"))
async def videos(message: Message):
    if not is_admin(message): return
    count = await database.db.videos.count_documents({})
    await message.answer(f"Videos: {count}")

@router.message(Command("grant"))
async def grant(message: Message):
    if not is_admin(message): return
    parts = message.text.split()
    if len(parts) != 3:
        await message.answer("ഉപയോഗം: /grant TELEGRAM_ID lifetime അല്ലെങ്കിൽ /grant TELEGRAM_ID 30")
        return
    try:
        tid = int(parts[1])
        days = None if parts[2].lower() == "lifetime" else int(parts[2])
        if days is not None and days < 1: raise ValueError()
    except ValueError:
        await message.answer("Telegram ID, days എന്നിവ ശരിയാണെന്ന് പരിശോധിക്കുക.")
        return
    ok = await grant_access(tid, days)
    await message.answer("Access grant ചെയ്തു." if ok else "User കണ്ടെത്തിയില്ല.")

@router.message(Command("revoke"))
async def revoke(message: Message):
    if not is_admin(message): return
    parts = message.text.split()
    if len(parts) != 2 or not parts[1].isdigit():
        await message.answer("ഉപയോഗം: /revoke TELEGRAM_ID")
        return
    await revoke_access(int(parts[1]))
    await message.answer("Access revoke ചെയ്തു.")

@router.message(F.video)
async def receive_video(message: Message):
    if not is_admin(message): return
    video = message.video
    await database.db.admin_uploads.update_one(
        {"admin_id": message.from_user.id},
        {"$set": {"file_id": video.file_id, "file_unique_id": video.file_unique_id, "step": "title", "updated_at": utcnow()}},
        upsert=True
    )
    await message.answer("വീഡിയോ ലഭിച്ചു. ഇനി title അയക്കുക.")

@router.message(F.text)
async def upload_metadata(message: Message):
    if not is_admin(message) or message.text.startswith("/"): return
    state = await database.db.admin_uploads.find_one({"admin_id": message.from_user.id})
    if not state:
        return
    if state.get("step") == "title":
        await database.db.admin_uploads.update_one({"_id": state["_id"]}, {"$set": {"title": message.text.strip(), "step": "category"}})
        await message.answer("Category അയക്കുക.")
    elif state.get("step") == "category":
        await database.db.admin_uploads.update_one({"_id": state["_id"]}, {"$set": {"category": message.text.strip(), "step": "tags"}})
        await message.answer("Tags comma-separated ആയി അയക്കുക. ഇല്ലെങ്കിൽ - അയക്കുക.")
    elif state.get("step") == "tags":
        tags = [] if message.text.strip() == "-" else [x.strip() for x in message.text.split(",") if x.strip()]
        inserted = await add_video(state["file_id"], state["file_unique_id"], state["title"], state["category"], tags, message.from_user.id)
        await database.db.admin_uploads.delete_one({"_id": state["_id"]})
        await message.answer("വീഡിയോ ചേർത്തു." if inserted else "Duplicate video; ചേർത്തിട്ടില്ല.")
