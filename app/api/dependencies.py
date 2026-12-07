"""Shared FastAPI dependencies."""

from __future__ import annotations

from functools import lru_cache

from app.config import AppConfig, load_config


@lru_cache(maxsize=1)
def get_app_config() -> AppConfig:
    """Return the process-wide AppConfig, loaded and validated exactly once."""
    return load_config()
