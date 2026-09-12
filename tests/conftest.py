"""Shared pytest fixtures.

Every fixture here is deterministic: fixed inputs, no randomness, no
network access, and no database connection, so the same test always
produces the same result in CI and locally.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from app.config import AppConfig, load_config

MINIMAL_VALID_CONFIG_YAML = """
environment: research
capital:
  total_capital: 500000.0
risk_limits:
  max_trade_risk_pct: 2.0
  max_portfolio_risk_pct: 6.0
  max_drawdown_pct: 10.0
  monthly_loss_limit_pct: 5.0
"""


@pytest.fixture
def minimal_config_yaml(tmp_path: Path) -> Path:
    """Write a minimal, valid config.yaml to a temp dir and return its path."""
    config_path = tmp_path / "config.yaml"
    config_path.write_text(MINIMAL_VALID_CONFIG_YAML, encoding="utf-8")
    return config_path


@pytest.fixture
def app_config(minimal_config_yaml: Path) -> AppConfig:
    """A validated AppConfig built from the minimal fixture config above."""
    return load_config(minimal_config_yaml)


@pytest.fixture
def deterministic_ohlcv() -> pd.DataFrame:
    """A small, fixed NIFTY-like daily OHLCV series with no randomness.

    Ten trading days of hand-picked values so indicator/regime/volatility
    tests written in later phases can assert exact expected outputs
    instead of statistical properties of random data.
    """
    dates = pd.date_range("2024-01-01", periods=10, freq="B")
    close = [21000, 21050, 21120, 21080, 21150, 21200, 21180, 21250, 21300, 21260]
    data = {
        "open": [c - 20 for c in close],
        "high": [c + 30 for c in close],
        "low": [c - 40 for c in close],
        "close": close,
        "volume": [100_000 + i * 1_000 for i in range(len(close))],
    }
    return pd.DataFrame(data, index=dates)
