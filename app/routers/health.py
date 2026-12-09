from fastapi import APIRouter, HTTPException, Request

from app.services.redis_client import check_redis_connection

router = APIRouter(prefix="/health", tags=["Health"])


from fastapi import APIRouter, HTTPException, Request

router = APIRouter(prefix="/health", tags=["Health"])


@router.get("/live")
async def liveness_check():
    return {"status": "alive", "service": "ai-api-gateway"}


@router.get("/ready")
async def readiness_check(request: Request):
    redis = request.app.state.redis

    try:
        await redis.ping()
    except Exception:
        raise HTTPException(status_code=503, detail="Redis is unavailable")

    return {"status": "ready", "redis": "connected"}
