import json
import logging

from app.core.logging import JsonFormatter


def test_sensitive_extras_are_redacted() -> None:
    record = logging.LogRecord("t", logging.INFO, "f", 1, "hello", None, None)
    record.lat = 6.5244  # type: ignore[attr-defined]
    record.device = "d1"  # type: ignore[attr-defined]
    out = json.loads(JsonFormatter().format(record))
    assert out["lat"] == "[redacted]"
    assert out["device"] == "d1"
    assert out["msg"] == "hello"
