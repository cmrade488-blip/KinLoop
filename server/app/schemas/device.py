"""Request and response bodies for /api/v1/devices."""

import uuid
from datetime import datetime

from pydantic import BaseModel, Field, field_validator


class DeviceCreateRequest(BaseModel):
    device_id: uuid.UUID
    name: str = Field(min_length=1, max_length=80)
    # base64 DER SubjectPublicKeyInfo (ECDSA P-256); verified by the registration proof.
    public_key: str = Field(min_length=1, max_length=512)
    platform: str = Field(min_length=1, max_length=32)
    app_version: str = Field(min_length=1, max_length=32)
    fcm_token: str | None = Field(default=None, max_length=512)

    @field_validator("name", "platform", "app_version")
    @classmethod
    def not_blank(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("must not be blank")
        return stripped


class DeviceUpdateRequest(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=80)
    fcm_token: str | None = Field(default=None, max_length=512)
    app_version: str | None = Field(default=None, min_length=1, max_length=32)

    @field_validator("name", "app_version")
    @classmethod
    def not_blank(cls, value: str | None) -> str | None:
        if value is None:
            return None
        stripped = value.strip()
        if not stripped:
            raise ValueError("must not be blank")
        return stripped


class DeviceResponse(BaseModel):
    id: uuid.UUID
    name: str
    public_key: str
    platform: str
    app_version: str
    fcm_token: str | None
    last_seen_at: datetime | None
    revoked_at: datetime | None
    created_at: datetime


class DeviceListResponse(BaseModel):
    devices: list[DeviceResponse]
