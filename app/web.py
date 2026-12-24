from fastapi import FastAPI
from app.db import db

app = FastAPI(title="Kallavedi Health")

@app.get("/health")
async def health():
    if db is None:
        return {"status": "starting"}
    try:
        await db.command("ping")
        return {"status": "ok"}
    except Exception:
        return {"status": "error"}
