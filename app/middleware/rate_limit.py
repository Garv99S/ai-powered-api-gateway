from fastapi import HTTPException, Request

from app.core.config import settings

RATE_LIMIT_SCRIPT = """
local current = redis.call('INCR', KEYS[1])

if current == 1 then
    redis.call('EXPIRE', KEYS[1], ARGV[1])
end

return current
"""


async def rate_limit(request: Request):
    client_ip = request.client.host if request.client else "unknown"
    key = f"rate_limit:{client_ip}"

    redis = request.app.state.redis

    try:
        current_count = await redis.eval(
            RATE_LIMIT_SCRIPT, 1, key, settings.RATE_LIMIT_WINDOW_SECONDS
        )
    except Exception as exc:
        print(f"REDIS RATE LIMIT ERROR: {type(exc).__name__}: {exc}")
        raise HTTPException(status_code=503, detail="Rate limiting service unavailable")

    if current_count > settings.RATE_LIMIT_REQUESTS:
        raise HTTPException(
            status_code=429, detail="Rate limit exceeded. Try again later."
        )
