from datetime import timedelta
import app.db as database
from app.db import utcnow

async def activate_stars_payment(message, premium_days):
    payment = message.successful_payment
    charge_id = payment.telegram_payment_charge_id
    user = await database.db.users.find_one({"telegram_id": message.from_user.id})
    if not user:
        return False
    try:
        await database.db.payments.insert_one({
            "user_id": user["_id"], "telegram_payment_charge_id": charge_id,
            "provider_payment_charge_id": payment.provider_payment_charge_id,
            "currency": payment.currency, "total_amount": payment.total_amount,
            "invoice_payload": payment.invoice_payload, "created_at": utcnow(),
        })
    except Exception as exc:
        if "duplicate" in str(exc).lower():
            return False
        raise
    current = user.get("premium_until")
    now = utcnow()
    if not current or current < now:
        current = now
    await database.db.users.update_one({"_id": user["_id"]},
        {"$set": {"tier": "premium", "premium_until": current + timedelta(days=premium_days)}})
    await database.db.subscriptions.insert_one({
        "user_id": user["_id"], "plan": "monthly", "starts_at": now,
        "expires_at": current + timedelta(days=premium_days), "payment_charge_id": charge_id,
        "status": "active",
    })
    return True
