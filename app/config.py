import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()

@dataclass(frozen=True)
class Settings:
    bot_token: str = os.getenv("BOT_TOKEN", "")
    admin_bot_token: str = os.getenv("ADMIN_BOT_TOKEN", "")
    mongo_uri: str = os.getenv("MONGO_URI", "")
    admin_telegram_id: int = int(os.getenv("ADMIN_TELEGRAM_ID", "0"))
    db_name: str = os.getenv("DB_NAME", "kallavedi")
    free_action_limit: int = int(os.getenv("FREE_ACTION_LIMIT", "7"))
    premium_price_xtr: int = int(os.getenv("PREMIUM_PRICE_XTR", "100"))
    premium_days: int = int(os.getenv("PREMIUM_DAYS", "30"))
    port: int = int(os.getenv("PORT", "10000"))
    log_level: str = os.getenv("LOG_LEVEL", "INFO")

settings = Settings()

def validate_settings() -> None:
    missing = []
    for key, value in {
        "BOT_TOKEN": settings.bot_token,
        "ADMIN_BOT_TOKEN": settings.admin_bot_token,
        "MONGO_URI": settings.mongo_uri,
        "ADMIN_TELEGRAM_ID": settings.admin_telegram_id,
    }.items():
        if not value:
            missing.append(key)
    if missing:
        raise RuntimeError("Missing required environment variables: " + ", ".join(missing))
