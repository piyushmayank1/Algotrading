"""Structured logging setup.

Every major engine (data, indicators, volatility, regime, options,
strategies, risk, backtest, portfolio, analytics) should use a logger from
here and log, at minimum:

  * input validation results
  * calculations performed (what was computed, from what inputs)
  * warnings (e.g. degraded/missing data, borderline conditions)
  * rejected trades ("NO TRADE" decisions) with the reason
  * errors

Logs are emitted as single-line JSON so they can be parsed, filtered, and
shipped to any log aggregator without a custom parser.
"""

from __future__ import annotations

import json
import logging
import sys
from datetime import UTC, datetime
from typing import Any

_CONFIGURED = False

_RESERVED_LOG_RECORD_ATTRS = frozenset(logging.LogRecord(
    name="", level=0, pathname="", lineno=0, msg="", args=(), exc_info=None,
).__dict__)


class _StdoutHandler(logging.StreamHandler):
    """A StreamHandler that always writes to the *current* ``sys.stdout``.

    Binding to ``sys.stdout`` once at configure time would keep writing to
    the original stream object even after something later replaces
    ``sys.stdout`` (e.g. pytest's output capturing, or a REPL) -- so each
    emit re-reads ``sys.stdout`` instead of relying on a stale reference.
    """

    def emit(self, record: logging.LogRecord) -> None:
        self.stream = sys.stdout
        super().emit(record)


class JsonFormatter(logging.Formatter):
    """Renders each log record as a single JSON line."""

    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            "timestamp": datetime.fromtimestamp(record.created, tz=UTC).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }

        # Any extra fields passed via `logger.info(..., extra={...})` are
        # included as-is so callers can attach structured context (e.g.
        # symbol, strategy_id, rejection_reason) without string-formatting.
        for key, value in record.__dict__.items():
            if key not in _RESERVED_LOG_RECORD_ATTRS and key not in payload:
                payload[key] = value

        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)

        return json.dumps(payload, default=str)


def configure_logging(level: str = "INFO") -> None:
    """Configure the root logger for structured (JSON) output.

    Safe to call more than once -- only the first call has an effect,
    which keeps handlers from being duplicated when many modules import
    ``get_logger`` during test collection or app startup.
    """
    global _CONFIGURED
    if _CONFIGURED:
        return

    handler = _StdoutHandler(stream=sys.stdout)
    handler.setFormatter(JsonFormatter())

    root = logging.getLogger()
    root.setLevel(level.upper())
    root.handlers = [handler]

    _CONFIGURED = True


def get_logger(name: str) -> logging.Logger:
    """Return a module-level logger, configuring logging on first use."""
    if not _CONFIGURED:
        configure_logging()
    return logging.getLogger(name)
