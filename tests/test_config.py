"""Tests for app.config: loading, validation, and the no-live-trading rule."""

from __future__ import annotations

from pathlib import Path

import pytest
from pydantic import ValidationError

from app.config import AppConfig, load_config
from app.config.settings import CapitalConfig, IndicatorConfig, RiskLimitsConfig


def test_load_config_from_repo_default() -> None:
    """configs/config.yaml at the repo root must load and validate as-is."""
    config = load_config()
    assert config.environment == "research"
    assert config.capital.total_capital > 0
    assert config.database.sqlalchemy_url.startswith("postgresql+psycopg://")


def test_load_minimal_config_fixture(app_config: AppConfig) -> None:
    assert app_config.capital.total_capital == 500000.0
    assert app_config.risk_limits.max_drawdown_pct == 10.0
    # Sections omitted from the minimal fixture fall back to their defaults.
    assert app_config.indicators.rsi_period == 14
    assert app_config.monte_carlo.num_simulations == 10_000


def test_missing_config_file_raises(tmp_path: Path) -> None:
    missing = tmp_path / "does_not_exist.yaml"
    with pytest.raises(FileNotFoundError):
        load_config(missing)


def test_unknown_top_level_key_is_rejected(tmp_path: Path) -> None:
    bad_yaml = tmp_path / "config.yaml"
    bad_yaml.write_text(
        """
environment: research
capital:
  total_capital: 100000.0
risk_limits:
  max_trade_risk_pct: 2.0
  max_portfolio_risk_pct: 6.0
  max_drawdown_pct: 10.0
  monthly_loss_limit_pct: 5.0
not_a_real_field: 123
""",
        encoding="utf-8",
    )
    with pytest.raises(ValidationError):
        load_config(bad_yaml)


def test_live_environment_is_rejected() -> None:
    """The system is research-first: 'live' must never validate."""
    with pytest.raises(ValidationError):
        AppConfig(
            environment="live",
            capital=CapitalConfig(total_capital=100_000.0),
            risk_limits=RiskLimitsConfig(
                max_trade_risk_pct=2.0,
                max_portfolio_risk_pct=6.0,
                max_drawdown_pct=10.0,
                monthly_loss_limit_pct=5.0,
            ),
        )


def test_negative_capital_is_rejected() -> None:
    with pytest.raises(ValidationError):
        CapitalConfig(total_capital=-1.0)


def test_empty_indicator_period_list_is_rejected() -> None:
    with pytest.raises(ValidationError):
        IndicatorConfig(sma_periods=[])


def test_risk_limits_out_of_range_is_rejected() -> None:
    with pytest.raises(ValidationError):
        RiskLimitsConfig(
            max_trade_risk_pct=150.0,  # > 100%, invalid
            max_portfolio_risk_pct=6.0,
            max_drawdown_pct=10.0,
            monthly_loss_limit_pct=5.0,
        )
