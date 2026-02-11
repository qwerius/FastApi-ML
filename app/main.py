from fastapi import FastAPI
from app.middleware.go_auth_middleware import GoAuthMiddleware
from app.middleware.go_auth_and_api_key_middleware import GoAuthAndAPIKeyMiddleware
from app.middleware.api_key_middleware import APIKeyMiddleware
from app.api.v1.predict_credit import router as predict_router

app = FastAPI(title="Service Resiko Kredit")
app.add_middleware(GoAuthAndAPIKeyMiddleware)
app.include_router(predict_router, prefix="/api/v1")