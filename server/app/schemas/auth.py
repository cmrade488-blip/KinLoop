"""Request and response bodies for /api/v1/auth."""

import uuid

from pydantic import BaseModel, EmailStr, Field, field_validator


class SignupRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)
    display_name: str = Field(min_length=1, max_length=80)

    @field_validator("password")
    @classmethod
    def password_policy(cls, value: str) -> str:
        """10 to 128 characters; empty and whitespace-only passwords are rejected."""
        if not value.strip():
            raise ValueError("password must not be blank")
        if len(value) < 10:
            raise ValueError("password must be at least 10 characters")
        return value

    @field_validator("display_name")
    @classmethod
    def display_name_not_blank(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("display_name must not be blank")
        return stripped


class VerifyRequest(BaseModel):
    email: EmailStr
    # Kept as a plain string so a malformed code gets the same generic answer as a
    # wrong one, instead of a 422 that would distinguish client error from bad code.
    code: str = Field(min_length=1, max_length=16)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)
    # Optional: links the issued refresh tokens to this device so revoking the
    # device can revoke them. Ignored when it does not match an owned, live device.
    device_id: uuid.UUID | None = None


class RefreshRequest(BaseModel):
    refresh_token: str = Field(min_length=1, max_length=512)


class LogoutRequest(BaseModel):
    refresh_token: str = Field(min_length=1, max_length=512)


class SignupResponse(BaseModel):
    status: str


class VerifyResponse(BaseModel):
    status: str


class LogoutResponse(BaseModel):
    status: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    expires_in: int
    # OAuth2 token_type header value, not a secret.
    token_type: str = "bearer"  # noqa: S105
