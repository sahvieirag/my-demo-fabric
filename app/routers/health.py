from fastapi import APIRouter

from app.config import settings

router = APIRouter()


@router.get("/health")
async def get_health():
    return {
        "status": "ok",
        "revision": settings.revision,
        "service": settings.service_name,
    }
