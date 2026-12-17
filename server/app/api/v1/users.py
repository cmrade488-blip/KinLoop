"""Current-user endpoints."""

from fastapi import APIRouter, Depends

from app.api.deps import get_current_user
from app.models import User
from app.schemas.user import UserResponse

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=UserResponse)
async def me(user: User = Depends(get_current_user)) -> UserResponse:
    """Profile of the authenticated user."""
    return UserResponse(id=user.id, email=user.email, display_name=user.display_name)
