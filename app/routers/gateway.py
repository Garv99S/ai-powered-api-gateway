from fastapi import APIRouter, Depends

from app.middleware.rate_limit import rate_limit
from app.routers.auth import get_current_user

router = APIRouter(prefix="/gateway", tags=["API Gateway"])


@router.get("/test", dependencies=[Depends(rate_limit)])
async def protected_gateway(current_user: dict = Depends(get_current_user)):
    return {
        "message": "Welcome to the protected API Gateway",
        "authenticated_user": current_user["username"],
        "access": "granted",
    }
