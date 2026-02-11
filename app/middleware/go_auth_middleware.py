from starlette.types import ASGIApp, Receive, Scope, Send
from starlette.responses import JSONResponse
import os
from dotenv import load_dotenv
import jwt
from jwt import PyJWTError

load_dotenv()

# Pastikan SECRET sama persis dengan Go
JWT_SECRET = os.getenv("JWT_SECRET")  # Default jika tidak ada di .env
JWT_SECRET = JWT_SECRET.strip()  # Hapus spasi/newline jika ada
print("DEBUG JWT_SECRET repr:", repr(JWT_SECRET), "len:", len(JWT_SECRET))

EXCLUDE_PATHS = ["/docs", "/redoc", "/openapi.json"]

class GoAuthMiddleware:
    """Middleware untuk verifikasi JWT Go Auth menggunakan PyJWT"""
    def __init__(self, app: ASGIApp):
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        # Cek apakah path termasuk yang tidak memerlukan token (untuk Swagger)
        if scope["path"] in EXCLUDE_PATHS:
            await self.app(scope, receive, send)
            return

        headers = dict(scope["headers"])
        go_token = None

        # Ambil dari cookie 'access_token'
        cookie_header = headers.get(b"cookie", b"").decode("utf-8", errors="ignore")
        print("DEBUG cookie_header:", cookie_header)

        for cookie_pair in cookie_header.split(";"):
            if "=" not in cookie_pair:
                continue
            k, v = cookie_pair.strip().split("=", 1)
            if k.strip() == "access_token":
                go_token = v.strip()
                break

        # Jika tidak ada di cookie, cek header Authorization
        if not go_token:
            auth_header = headers.get(b"authorization", b"").decode("utf-8", errors="ignore")
            if auth_header.lower().startswith("bearer "):
                go_token = auth_header[7:].strip()

        # Verifikasi JWT menggunakan PyJWT
        if not go_token:
            print("DEBUG No token found")
            response = JSONResponse({"detail": "Unauthorized: No token provided"}, status_code=403)
            await response(scope, receive, send)
            return

        try:
            # Decode dan verifikasi (termasuk signature dan exp)
            payload = jwt.decode(go_token, JWT_SECRET, algorithms=["HS256"])
            print("✅ JWT valid (PyJWT):", payload)
            
            # Opsional: Simpan payload ke scope untuk digunakan di endpoint (misal user_id)
            scope["user"] = payload  # Akses di endpoint via request.scope["user"]
            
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

        # Jika valid, lanjut ke route
        await self.app(scope, receive, send)