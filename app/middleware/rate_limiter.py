import time
from starlette.middleware.base import BaseHTTPMiddleware
from fastapi import Request, HTTPException
from app.cache.redis import redis_client
from jose import jwt, JWTError
from app.core.config import SECRET_KEY, ALGORITHM


class RateLimiterMiddleware(BaseHTTPMiddleware):

    def __init__(self, app, limit=100, window=60):
        super().__init__(app)
        self.limit = limit
        self.window = window

    async def dispatch(self, request: Request, call_next):

        auth = request.headers.get("authorization")

        if auth and auth.startswith("Bearer "):
            token = auth.split(" ")[1]
            try:
                payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
                user = payload.get("sub", "anonymous")
            except JWTError:
                user = "anonymous"
        else:
            user = "anonymous"

        # 🔑 Rate limit key
        key = f"rate_limit:{user}"

        # 🔍 Get current count
        current = redis_client.get(key)

        if current is not None:
            if isinstance(current, bytes):
                current = current.decode("utf-8")

            if int(current) >= self.limit: 
                raise HTTPException(status_code=429, detail="Too Many Requests")

        # ⚡ Increment count (atomic)
        pipe = redis_client.pipeline()
        pipe.incr(key, 1)
        pipe.expire(key, self.window)
        pipe.execute()

        response = await call_next(request)
        return response