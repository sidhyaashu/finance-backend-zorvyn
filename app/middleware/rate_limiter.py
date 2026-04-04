import time
from starlette.middleware.base import BaseHTTPMiddleware
from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse
from app.cache.redis import redis_client
from jose import jwt, JWTError
from app.core.config import SECRET_KEY, ALGORITHM
from app.core.constants import RATE_LIMIT_REQUESTS, RATE_LIMIT_WINDOW


class RateLimiterMiddleware(BaseHTTPMiddleware):

    def __init__(self, app, limit=RATE_LIMIT_REQUESTS, window=RATE_LIMIT_WINDOW):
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
                return JSONResponse(
                    status_code=429,
                    content={"message": "Too many requests. Please slow down."},
                    headers={"Retry-After": str(self.window)}
                )

        # ⚡ Increment count (atomic)
        try:
            pipe = redis_client.pipeline()
            pipe.incr(key, 1)
            pipe.expire(key, self.window)
            pipe.execute()
        except Exception as e:
            # Fallback: Don't block the request if Redis is down in production
            pass

        response = await call_next(request)
        return response