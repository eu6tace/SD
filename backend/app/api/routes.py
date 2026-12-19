from fastapi import APIRouter, Depends
from app.api.deps import require_owner

router = APIRouter(prefix="/api")


@router.get("/me")
async def me(user: dict = Depends(require_owner)):
    return {"id": user["id"], "first_name": user.get("first_name", "")}


@router.get("/dashboard")
async def dashboard(_: dict = Depends(require_owner)):
    # Metrics remain unavailable until collectors have real observations.
    return {"channels": [], "summary": {"subscribers": None, "growth_7d": None, "posts_7d": 0}}
