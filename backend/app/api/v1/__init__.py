from fastapi import APIRouter
from app.api.v1 import upload, auto_process, templates, history

api_router = APIRouter()
api_router.include_router(upload.router, tags=["upload"])
api_router.include_router(auto_process.router, tags=["process"])
api_router.include_router(templates.router, tags=["templates"])
api_router.include_router(history.router, tags=["history"])
