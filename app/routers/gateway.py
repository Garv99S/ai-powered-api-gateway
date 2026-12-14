from fastapi import APIRouter, Depends, Request, Response

from app.middleware.rate_limit import rate_limit
from app.routers.auth import get_current_user
from app.services.proxy import forward_request

router = APIRouter(prefix="/gateway", tags=["API Gateway"])


@router.get("/test", dependencies=[Depends(rate_limit)])
async def protected_gateway(current_user: dict = Depends(get_current_user)):
    return {
        "message": "Welcome to the protected API Gateway",
        "authenticated_user": current_user["username"],
        "access": "granted",
    }


@router.api_route(
    "/proxy/{path:path}",
    methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
)
async def proxy_request(
    path: str,
    request: Request,
    current_user: dict = Depends(get_current_user),
    _: None = Depends(rate_limit),
):
    body = await request.body()

    upstream_response = await forward_request(
        method=request.method,
        path=path,
        query_string=request.url.query,
        headers=dict(request.headers),
        body=body,
    )

    excluded_response_headers = {
        "connection",
        "keep-alive",
        "proxy-authenticate",
        "proxy-authorization",
        "te",
        "trailers",
        "transfer-encoding",
        "upgrade",
        "content-length",
    }

    response_headers = {
        key: value
        for key, value in upstream_response.headers.items()
        if key.lower() not in excluded_response_headers
    }

    return Response(
        content=upstream_response.content,
        status_code=upstream_response.status_code,
        headers=response_headers,
    )
