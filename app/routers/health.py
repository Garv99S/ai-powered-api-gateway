from fastapi import APIRouter

router = APIRouter(
    prefix="/health",
    tags=["Health"]
)


@router.get("/live")
async def liveness_check():

    return {
        "status": "alive",
        "service": "ai-api-gateway"
    }