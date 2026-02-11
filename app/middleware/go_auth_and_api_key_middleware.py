
from starlette.types import ASGIApp, Receive, Scope, Send
from starlette.responses import JSONResponse
from fastapi import Request
import os
from dotenv import load_dotenv
import jwt
from jwt import PyJWTError
from app.database.db import is_valid_api_key

load_dotenv()

JWT_SECRET = os.getenv("JWT_SECRET")
JWT_SECRET = JWT_SECRET.strip()
print("DEBUG JWT_SECRET repr:", repr(JWT_SECRET), "len:", len(JWT_SECRET))

EXCLUDE_PATHS = ["/docs", "/redoc", "/openapi.json"]

class GoAuthAndAPIKeyMiddleware:
    def __init__(self, app: ASGIApp):
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        if scope["path"] in EXCLUDE_PATHS:
            await self.app(scope, receive, send)
            return

        headers = dict(scope["headers"])
        go_token = None

        cookie_header = headers.get(b"cookie", b"").decode("utf-8", errors="ignore")
        print("DEBUG cookie_header:", cookie_header)

        for cookie_pair in cookie_header.split(";"):
            if "=" not in cookie_pair:
                continue
            k, v = cookie_pair.strip().split("=", 1)
            if k.strip() == "access_token":
                go_token = v.strip()
                break

        if not go_token:
            auth_header = headers.get(b"authorization", b"").decode("utf-8", errors="ignore")
            if auth_header.lower().startswith("bearer "):
                go_token = auth_header[7:].strip()

        if not go_token:
            print("DEBUG No token found")
            response = JSONResponse({"detail": "Unauthorized: No token provided"}, status_code=403)
            await response(scope, receive, send)
            return

        try:
            payload = jwt.decode(go_token, JWT_SECRET, algorithms=["HS256"])
            print("✅ JWT valid (PyJWT):", payload)
            scope["user"] = payload
        except jwt.ExpiredSignatureError:
            print("❌ Token expired")
            response = JSONResponse({"detail": "Unauthorized: Token expired"}, status_code=403)
            await response(scope, receive, send)
            return
        except jwt.InvalidTokenError as e:
            print("❌ Invalid token:", str(e))
            response = JSONResponse({"detail": f"Unauthorized: {str(e)}"}, status_code=403)
            await response(scope, receive, send)
            return
        except PyJWTError as e:
            print("❌ JWT decode error:", str(e))
            response = JSONResponse({"detail": "Unauthorized: Invalid token"}, status_code=403)
            await response(scope, receive, send)
            return

        request = Request(scope, receive=receive)
        api_key = request.headers.get("X-API-Key")
        #if not api_key or not is_valid_api_key(api_key):
        if not api_key :
            response = JSONResponse({"detail": "Missing or invalid API Key"}, status_code=403)
            await response(scope, receive, send)
            return

        await self.app(scope, receive, send)
