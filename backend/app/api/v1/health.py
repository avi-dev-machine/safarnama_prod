"""
SAFARNAMA - Health Check Endpoints
"""
from fastapi import APIRouter
from app.core.config import settings

router = APIRouter()


@router.get("/health")
async def health():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
    }


@router.get("/ready")
async def ready():
    """Readiness probe."""
    # Could add database connectivity check here
    return {"status": "ready"}
