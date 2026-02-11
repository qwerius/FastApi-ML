# app/middleware/api_key_middleware.py
from fastapi import Request
from starlette.responses import JSONResponse
from app.database.db import is_valid_api_key

class APIKeyMiddleware:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        request = Request(scope, receive=receive)
        api_key = request.headers.get("X-API-Key")

        if not api_key or not is_valid_api_key(api_key):
            response = JSONResponse(
                {"detail": "Missing or invalid API Key"},
                status_code=403
            )
            await response(scope, receive, send)
            return

        await self.app(scope, receive, send)
