from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.api.routes import router
from app.db.session import engine

app = FastAPI(title="TG Analytics API", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://web.telegram.org", "https://telegram.org"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "DELETE"],
    allow_headers=["*"],
)
app.include_router(router)


@app.get("/health/live")
async def liveness():
    """Process-level liveness; does not claim that dependencies are ready."""
    return {"status": "ok"}


@app.get("/health/ready")
async def readiness():
    """Readiness check verifies that PostgreSQL accepts a simple query."""
    try:
        async with engine.connect() as connection:
            await connection.execute(text("SELECT 1"))
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=503, detail="database_unavailable") from exc
    return {"status": "ready", "database": "ok"}


@app.get("/health")
async def health():
    # Keep the original endpoint as a readiness-compatible health check.
    return await readiness()
