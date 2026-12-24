from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery, LabeledPrice, InlineKeyboardMarkup, InlineKeyboardButton, PreCheckoutQuery
from app.config import settings
from app.services.users import ensure_user, can_use, record_action, remaining_actions, has_premium
from app.services.catalog import search_videos, list_videos, categories, increment_views
from app.services.payments import activate_stars_payment
from app.db import db

router = Router()

def page_keyboard(page, mode):
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="⬅️", callback_data=f"page:{mode}:{max(0,page-1)}"),
        InlineKeyboardButton(text="➡️", callback_data=f"page:{mode}:{page+1}")
    ]])

async def send_results(target, videos, page, mode):
    if not videos:
        await target.answer("ഫലങ്ങളൊന്നും കണ്ടെത്തിയില്ല.")
        return
    for video in videos:
        await target.answer_video(video["file_id"], caption=video["title"])
    await target.answer("കൂടുതൽ വീഡിയോകൾ:", reply_markup=page_keyboard(page, mode))

@router.message(Command("start"))
async def start(message: Message):
    await ensure_user(message.from_user)
    await message.answer("Kallavedi-ലേക്ക് സ്വാഗതം. /help ഉപയോഗിച്ച് കമാൻഡുകൾ കാണാം.")

@router.message(Command("help"))
async def help_cmd(message: Message):
    await message.answer("/search വാക്ക് — വീഡിയോകൾ തിരയുക\n/browse — പുതിയ വീഡിയോകൾ\n/plans — Premium പ്ലാൻ\n/status — അക്കൗണ്ട് നില\n/premium — Premium വാങ്ങുക")

@router.message(Command("search"))
async def search(message: Message):
    user = await ensure_user(message.from_user)
    query = message.text.partition(" ")[2].strip()
    if not query:
        await message.answer("ഉദാഹരണം: /search comedy")
        return
    if not await can_use(user, settings.free_action_limit):
        await message.answer("നിങ്ങളുടെ Free quota കഴിഞ്ഞു. /plans പരിശോധിക്കുക.")
        return
    results = await search_videos(query)
    if not results:
        await message.answer("ഫലങ്ങളൊന്നും കണ്ടെത്തിയില്ല. Quota കുറച്ചിട്ടില്ല.")
        return
    if not await has_premium(user):
        await record_action(user["_id"], "search", message.message_id)
    await send_results(message, results, 0, "search")

@router.message(Command("browse"))
async def browse(message: Message):
    user = await ensure_user(message.from_user)
    if not await can_use(user, settings.free_action_limit):
        await message.answer("Free quota കഴിഞ്ഞു. /plans പരിശോധിക്കുക.")
        return
    results = await list_videos("latest")
    if not results:
        await message.answer("ഇപ്പോൾ വീഡിയോകൾ ലഭ്യമല്ല.")
        return
    if not await has_premium(user):
        await record_action(user["_id"], "browse", message.message_id)
    await send_results(message, results, 0, "latest")

@router.callback_query(F.data.startswith("page:"))
async def paginate(call: CallbackQuery):
    _, mode, page_s = call.data.split(":")
    page = int(page_s)
    videos = await list_videos("popular" if mode == "popular" else "latest", page)
    if videos:
        for video in videos:
            await call.message.answer_video(video["file_id"], caption=video["title"])
        await call.message.answer("പേജ്:", reply_markup=page_keyboard(page, mode))
    else:
        await call.answer("കൂടുതൽ ഫലങ്ങളില്ല.", show_alert=True)
    await call.answer()

@router.message(Command("plans"))
async def plans(message: Message):
    await message.answer(f"Premium: {settings.premium_price_xtr} Telegram Stars / {settings.premium_days} ദിവസം. വാങ്ങാൻ /premium അയക്കുക.")

@router.message(Command("status"))
async def status(message: Message):
    user = await ensure_user(message.from_user)
    premium = await has_premium(user)
    remaining = "Unlimited" if premium else str(await remaining_actions(user, settings.free_action_limit))
    await message.answer(f"Tier: {user.get('tier','free')}\nPremium: {'Yes' if premium else 'No'}\nFree actions remaining: {remaining}")

@router.message(Command("premium"))
async def premium(message: Message):
    await ensure_user(message.from_user)
    await message.answer_invoice(
        title="Kallavedi Premium",
        description=f"{settings.premium_days} ദിവസത്തെ Premium access",
        payload=f"kallavedi-premium:{message.from_user.id}:{message.message_id}",
        currency="XTR",
        prices=[LabeledPrice(label="Premium", amount=settings.premium_price_xtr)],
        provider_token="",
    )

@router.pre_checkout_query()
async def pre_checkout(query: PreCheckoutQuery):
    expected = f"kallavedi-premium:{query.from_user.id}:"
    if query.currency != "XTR" or not query.invoice_payload.startswith(expected) or query.total_amount != settings.premium_price_xtr:
        await query.answer(ok=False, error_message="Payment validation failed.")
        return
    await query.answer(ok=True)

@router.message(F.successful_payment)
async def successful_payment(message: Message):
    activated = await activate_stars_payment(message, settings.premium_days)
    await message.answer("Payment സ്ഥിരീകരിച്ചു. Premium സജീവമാക്കി." if activated else "ഈ payment ഇതിനകം process ചെയ്തിട്ടുണ്ട്.")
