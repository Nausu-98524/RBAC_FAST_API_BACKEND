from app.schemas import auth_schemas
from fastapi import APIRouter
from app.api.v1.endpoints import auth
from app.api.v1.endpoints import users, groups, permissions, logs, navigation

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(users.router, prefix="/users", tags=["User Master"])
api_router.include_router(groups.router, prefix="/groups", tags=["Group Master"])
api_router.include_router(permissions.router, prefix="/permissions", tags=["Permissions"])
api_router.include_router(logs.router, prefix="/logs", tags=["Logs"])
api_router.include_router(navigation.router, prefix="/navigation", tags=["Navigation"])