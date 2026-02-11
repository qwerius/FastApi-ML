import os
import jwt
from dotenv import load_dotenv

load_dotenv()

JWT_SECRET = os.getenv("JWT_SECRET")
print("DEBUG JWT_SECRET repr:", repr(JWT_SECRET))

token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJleHAiOjE3NzA4Mjg4MzIsInVzZXJfaWQiOjEsInVzZXJfcm9sZXMiOlsicGVsYW5nZ2FuIl19.auNCaNzpV3aM-MaP2gwZn7n7fdYgZq3o2hH-Qo5PuEQ"

try:
    payload = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
    print("✅ JWT valid:", payload)
except jwt.PyJWTError as e:
    print("❌ JWT invalid:", e)
