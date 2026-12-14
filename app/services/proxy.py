import httpx
from fastapi import HTTPException

from app.core.config import settings

TIMEOUT = httpx.Timeout(10.0)


async def forward_request(
    method: str,
    path: str,
    query_string: str,
    headers: dict,
    body: bytes,
):
    url = f"{settings.DOWNSTREAM_BASE_URL.rstrip('/')}/{path.lstrip('/')}"

    # Do not forward hop-by-hop headers or client credentials.
    excluded_headers = {
        "host",
        "connection",
        "keep-alive",
        "proxy-authenticate",
        "proxy-authorization",
        "te",
        "trailers",
        "transfer-encoding",
        "upgrade",
        "authorization",
        "content-length",
    }

    forwarded_headers = {
        key: value
        for key, value in headers.items()
        if key.lower() not in excluded_headers
    }

    if query_string:
        url = f"{url}?{query_string}"

    try:
        async with httpx.AsyncClient(timeout=TIMEOUT) as client:
            response = await client.request(
                method=method,
                url=url,
                headers=forwarded_headers,
                content=body,
            )

        return response

    except httpx.TimeoutException:
        raise HTTPException(
            status_code=504,
            detail="Downstream service timed out",
        )

    except httpx.RequestError:
        raise HTTPException(
            status_code=502,
            detail="Unable to reach downstream service",
        )
