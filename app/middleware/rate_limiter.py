import time
from starlette.middleware.base import BaseHTTPMiddleware
from fastapi import Request, HTTPException
from app.cache.redis import redis_client


class RateLimiterMiddleware(BaseHTTPMiddleware):

    def __init__(self, app, limit=100, window=60):
        super().__init__(app)
        self.limit = limit
        self.window = window

    async def dispatch(self, request: Request, call_next):

        user = request.headers.get("authorization", "anonymous")
        key = f"rate_limit:{user}"

        current = redis_client.get(key)

        if current is not None:
            if isinstance(current, bytes):
                current = current.decode("utf-8")

            if int(current) >= self.limit:
                raise HTTPException(status_code=429, detail="Too Many Requests")

        pipe = redis_client.pipeline()
        pipe.incr(key, 1)
        pipe.expire(key, self.window)
        pipe.execute()

        response = await call_next(request)
        return response