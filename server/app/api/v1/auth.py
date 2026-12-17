"""Authentication endpoints. All business logic lives in app.services.auth."""

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_email_sender, rate_limit
from app.core.config import Settings, get_settings
from app.core.errors import ApiError
from app.db import get_session
from app.schemas.auth import (
    LoginRequest,
    LogoutRequest,
    LogoutResponse,
    RefreshRequest,
    SignupRequest,
    SignupResponse,
    TokenResponse,
    VerifyRequest,
    VerifyResponse,
)
from app.services import auth as auth_service
from app.services.email import EmailSender

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post(
    "/signup",
    status_code=status.HTTP_202_ACCEPTED,
    response_model=SignupResponse,
)
async def signup(
    body: SignupRequest,
    _: None = Depends(rate_limit("signup")),
    session: AsyncSession = Depends(get_session),
    settings: Settings = Depends(get_settings),
    sender: EmailSender = Depends(get_email_sender),
) -> SignupResponse:
    """Create an account and send a verification code. Answer is identical for existing accounts."""
    await auth_service.signup(
        session,
        sender,
        settings,
        email=body.email,
        password=body.password,
        display_name=body.display_name,
    )
    return SignupResponse(status="pending_verification")


@router.post("/verify", response_model=VerifyResponse)
async def verify(
    body: VerifyRequest,
    _: None = Depends(rate_limit("verify")),
    session: AsyncSession = Depends(get_session),
    settings: Settings = Depends(get_settings),
) -> VerifyResponse:
    """Mark the email verified. Wrong, expired and exhausted codes share one error."""
    if not await auth_service.verify_email(session, settings, email=body.email, code=body.code):
        raise ApiError(400, "invalid_code", "The verification code is invalid or has expired.")
    return VerifyResponse(status="verified")


@router.post("/login", response_model=TokenResponse)
async def login(
    body: LoginRequest,
    _: None = Depends(rate_limit("login")),
    session: AsyncSession = Depends(get_session),
    settings: Settings = Depends(get_settings),
) -> TokenResponse:
    """Exchange credentials for an access and refresh token. One generic failure."""
    pair = await auth_service.login(
        session,
        settings,
        email=body.email,
        password=body.password,
        device_id=body.device_id,
    )
    if pair is None:
        raise ApiError(401, "invalid_credentials", "Invalid email or password.")
    return TokenResponse(
        access_token=pair.access_token,
        refresh_token=pair.refresh_token,
        expires_in=pair.expires_in,
    )


@router.post("/refresh", response_model=TokenResponse)
async def refresh(
    body: RefreshRequest,
    _: None = Depends(rate_limit("refresh")),
    session: AsyncSession = Depends(get_session),
    settings: Settings = Depends(get_settings),
) -> TokenResponse:
    """Rotate the refresh token. Reusing a spent token revokes the whole family."""
    pair = await auth_service.rotate_refresh_token(session, settings, raw_token=body.refresh_token)
    if pair is None:
        raise ApiError(401, "invalid_refresh_token", "Invalid or expired refresh token.")
    return TokenResponse(
        access_token=pair.access_token,
        refresh_token=pair.refresh_token,
        expires_in=pair.expires_in,
    )


@router.post("/logout", response_model=LogoutResponse)
async def logout(
    body: LogoutRequest,
    session: AsyncSession = Depends(get_session),
) -> LogoutResponse:
    """Revoke every refresh token in the presented token's family."""
    await auth_service.revoke_refresh_family(session, raw_token=body.refresh_token)
    return LogoutResponse(status="logged_out")
