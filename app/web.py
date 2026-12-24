from fastapi import FastAPI
import app.db as database

app = FastAPI(title="Kallavedi Health")


@app.get("/health")
async def health():
    if database.db is None:
        return {"status": "starting"}

    try:
        await database.db.command("ping")
        return {"status": "ok"}
    except Exception:
        return {"status": "error"}
