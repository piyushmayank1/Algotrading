"""Smoke tests: the package imports cleanly and the architecture is in place.

These tests intentionally know nothing about strategy logic -- that is not
implemented yet. They only verify that the scaffolding (subpackages,
config, logging) is wired together correctly.
"""

from __future__ import annotations

import importlib

import pandas as pd
import pytest

import app

SUBPACKAGES = [
    "app.config",
    "app.data",
    "app.indicators",
    "app.volatility",
    "app.regime",
    "app.options",
    "app.strategies",
    "app.risk",
    "app.backtest",
    "app.portfolio",
    "app.analytics",
    "app.api",
    "app.utils",
]


def test_package_has_version() -> None:
    assert app.__version__


@pytest.mark.parametrize("module_name", SUBPACKAGES)
def test_subpackage_imports_and_documents_responsibility(module_name: str) -> None:
    module = importlib.import_module(module_name)
    assert module.__doc__ and module.__doc__.strip(), (
        f"{module_name} must document its responsibility in its module docstring"
    )


def test_logging_utility_emits_structured_json(capsys: pytest.CaptureFixture[str]) -> None:
    from app.utils.logging_config import get_logger

    logger = get_logger("test.smoke")
    logger.info("smoke test log", extra={"context": "smoke"})

    captured = capsys.readouterr()
    assert "smoke test log" in captured.out
    assert '"context": "smoke"' in captured.out


def test_deterministic_ohlcv_fixture_is_well_formed(deterministic_ohlcv: pd.DataFrame) -> None:
    assert len(deterministic_ohlcv) == 10
    assert list(deterministic_ohlcv.columns) == ["open", "high", "low", "close", "volume"]
    assert deterministic_ohlcv.index.is_monotonic_increasing
    # high must never be below close, low must never be above close --
    # a basic sanity check any future OHLCV fixture must also satisfy.
    assert (deterministic_ohlcv["high"] >= deterministic_ohlcv["close"]).all()
    assert (deterministic_ohlcv["low"] <= deterministic_ohlcv["close"]).all()
