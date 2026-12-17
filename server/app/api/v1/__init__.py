"""Versioned API router: everything under /api/v1."""

from fastapi import APIRouter

from app.api.v1 import auth, devices, users

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(auth.router)
api_router.include_router(devices.router)
api_router.include_router(users.router)

__all__ = ["api_router"]
