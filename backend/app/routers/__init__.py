"""FastAPI路由集合。"""

from fastapi import APIRouter

from . import grades


api_router = APIRouter()
api_router.include_router(grades.router)


__all__ = ["api_router"]

