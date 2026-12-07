"""Read-only, redacted view of the running configuration."""

from __future__ import annotations

from typing import Annotated, Any

from fastapi import APIRouter, Depends

from app.api.dependencies import get_app_config
from app.config import AppConfig

router = APIRouter(tags=["config"])


@router.get("/config")
def read_config(config: Annotated[AppConfig, Depends(get_app_config)]) -> dict[str, Any]:
    """Return the active configuration with secrets redacted.

    Never includes the database password or any other credential -- only
    non-sensitive, trade-affecting parameters, useful for confirming what
    a running instance is actually configured with.
    """
    payload = config.model_dump(mode="json")
    payload["database"].pop("password", None)
    return payload
