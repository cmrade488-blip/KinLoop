import json
import logging
import sys
from datetime import UTC, datetime
from typing import Any

# Never log coordinates, tokens or passwords. Keys below are redacted if ever passed as extras.
_SENSITIVE = {
    "lat",
    "lng",
    "latitude",
    "longitude",
    "password",
    "token",
    "authorization",
    "secret",
    "access_token",
    "refresh_token",
    "code",
    "password_hash",
    "code_hash",
    "token_hash",
}
_RESERVED = set(logging.LogRecord("", 0, "", 0, "", None, None).__dict__) | {"message", "asctime"}


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            "ts": datetime.now(UTC).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "msg": record.getMessage(),
        }
        for key, value in record.__dict__.items():
            if key in _RESERVED or key.startswith("_"):
                continue
            payload[key] = "[redacted]" if key.lower() in _SENSITIVE else value
        if record.exc_info:
            payload["exc"] = self.formatException(record.exc_info)
        return json.dumps(payload, default=str)


def configure_logging(level: str = "INFO") -> None:
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JsonFormatter())
    root = logging.getLogger()
    root.handlers[:] = [handler]
    root.setLevel(level.upper())
