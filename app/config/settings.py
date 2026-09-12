"""Typed application configuration.

All tunable parameters for the system are declared here as Pydantic
models and are populated from ``configs/config.yaml`` (or another path
passed explicitly / via the ``NIFTY_CONFIG_PATH`` environment variable).

Strategy, risk, and backtest code must obtain thresholds, capital, and
cost assumptions from an ``AppConfig`` instance -- never hard-code them.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, ConfigDict, Field, field_validator

_REPO_ROOT = Path(__file__).resolve().parents[2]
_DEFAULT_CONFIG_PATH = _REPO_ROOT / "configs" / "config.yaml"


class StrictModel(BaseModel):
    """Base model that rejects unknown keys so config typos fail loudly."""

    model_config = ConfigDict(extra="forbid", frozen=True)


class CapitalConfig(StrictModel):
    """Trading capital assumptions. Never hard-code capital in strategy code."""

    total_capital: float = Field(gt=0, description="Total capital allocated to the system, in INR.")
    currency: str = "INR"


class RiskLimitsConfig(StrictModel):
    """Portfolio- and trade-level risk limits enforced by ``app.risk``."""

    max_trade_risk_pct: float = Field(
        gt=0, le=100, description="Max capital at risk on a single trade, as % of total_capital."
    )
    max_portfolio_risk_pct: float = Field(
        gt=0, le=100, description="Max aggregate capital at risk across all open positions, as %."
    )
    max_drawdown_pct: float = Field(
        gt=0, le=100, description="Max peak-to-trough drawdown before the system halts new trades."
    )
    monthly_loss_limit_pct: float = Field(
        gt=0, le=100, description="Max cumulative loss in a calendar month, as % of total_capital."
    )


class IndicatorConfig(StrictModel):
    """Lookback periods for technical indicators. No period may be hard-coded elsewhere."""

    sma_periods: list[int] = Field(default_factory=lambda: [20, 50, 200])
    ema_periods: list[int] = Field(default_factory=lambda: [9, 21])
    rsi_period: int = Field(default=14, gt=1)
    atr_period: int = Field(default=14, gt=1)
    adx_period: int = Field(default=14, gt=1)
    bollinger_period: int = Field(default=20, gt=1)
    bollinger_std_dev: float = Field(default=2.0, gt=0)

    @field_validator("sma_periods", "ema_periods")
    @classmethod
    def _non_empty_positive(cls, value: list[int]) -> list[int]:
        if not value:
            raise ValueError("period list must not be empty")
        if any(period <= 0 for period in value):
            raise ValueError("all periods must be positive")
        return value


class VolatilityConfig(StrictModel):
    """Lookback windows used for historical/implied volatility analytics."""

    historical_vol_lookback_days: int = Field(default=30, gt=0)
    iv_lookback_days: int = Field(default=252, gt=0)
    iv_rank_lookback_days: int = Field(default=252, gt=0)
    iv_percentile_lookback_days: int = Field(default=252, gt=0)


class StrategyThresholdsConfig(StrictModel):
    """Generic thresholds strategy code reads instead of hard-coding.

    Populated with placeholder defaults in this scaffolding phase; specific
    strategies (added in a later phase) will read named fields from this
    model rather than embedding numeric literals.
    """

    min_iv_rank_for_premium_selling: float = Field(default=50.0, ge=0, le=100)
    max_iv_rank_for_premium_buying: float = Field(default=30.0, ge=0, le=100)
    trend_strength_adx_threshold: float = Field(default=25.0, gt=0)
    range_bound_atr_pct_threshold: float = Field(default=1.0, gt=0)


class TransactionCostConfig(StrictModel):
    """Per-trade transaction cost assumptions used by the backtest engine."""

    brokerage_per_lot: float = Field(default=20.0, ge=0)
    exchange_txn_charge_pct: float = Field(default=0.05, ge=0)
    stt_pct: float = Field(
        default=0.05, ge=0, description="Securities Transaction Tax, % of premium."
    )
    gst_pct: float = Field(
        default=18.0, ge=0, description="GST on brokerage + exchange charges."
    )
    stamp_duty_pct: float = Field(default=0.003, ge=0)


class SlippageConfig(StrictModel):
    """Slippage assumptions applied to every simulated fill."""

    slippage_pct: float = Field(default=0.05, ge=0, description="Slippage as % of traded price.")
    slippage_ticks: int = Field(default=1, ge=0, description="Minimum slippage in exchange ticks.")


class MonteCarloConfig(StrictModel):
    """Monte Carlo simulation settings used by ``app.analytics``."""

    num_simulations: int = Field(default=10_000, gt=0)
    random_seed: int = Field(default=42)
    confidence_levels: list[float] = Field(default_factory=lambda: [0.95, 0.99])

    @field_validator("confidence_levels")
    @classmethod
    def _valid_confidence_levels(cls, value: list[float]) -> list[float]:
        if not value:
            raise ValueError("confidence_levels must not be empty")
        if any(not (0 < level < 1) for level in value):
            raise ValueError("confidence levels must be between 0 and 1 (exclusive)")
        return value


class DatabaseConfig(StrictModel):
    """PostgreSQL connection settings.

    ``password`` may be left blank in ``configs/config.yaml`` and supplied
    instead via the ``NIFTY_DB_PASSWORD`` environment variable so secrets
    never need to be committed to source control.
    """

    host: str = "localhost"
    port: int = Field(default=5432, gt=0, le=65535)
    name: str = "nifty_research"
    user: str = "nifty_app"
    password: str = ""
    echo: bool = False

    @property
    def sqlalchemy_url(self) -> str:
        password = self.password or os.environ.get("NIFTY_DB_PASSWORD", "")
        auth = f"{self.user}:{password}" if password else self.user
        return f"postgresql+psycopg://{auth}@{self.host}:{self.port}/{self.name}"


class LoggingConfig(StrictModel):
    """Structured logging configuration."""

    level: str = "INFO"

    @field_validator("level")
    @classmethod
    def _valid_level(cls, value: str) -> str:
        valid = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
        if value.upper() not in valid:
            raise ValueError(f"level must be one of {sorted(valid)}")
        return value.upper()


class AppConfig(StrictModel):
    """Root configuration object for the entire system."""

    environment: str = Field(
        default="research",
        description="research | paper | live (live is not implemented).",
    )
    capital: CapitalConfig
    risk_limits: RiskLimitsConfig
    indicators: IndicatorConfig = Field(default_factory=IndicatorConfig)
    volatility: VolatilityConfig = Field(default_factory=VolatilityConfig)
    strategy_thresholds: StrategyThresholdsConfig = Field(default_factory=StrategyThresholdsConfig)
    transaction_costs: TransactionCostConfig = Field(default_factory=TransactionCostConfig)
    slippage: SlippageConfig = Field(default_factory=SlippageConfig)
    monte_carlo: MonteCarloConfig = Field(default_factory=MonteCarloConfig)
    database: DatabaseConfig = Field(default_factory=DatabaseConfig)
    logging: LoggingConfig = Field(default_factory=LoggingConfig)

    @field_validator("environment")
    @classmethod
    def _no_live_yet(cls, value: str) -> str:
        allowed = {"research", "paper", "live"}
        if value not in allowed:
            raise ValueError(f"environment must be one of {sorted(allowed)}")
        if value == "live":
            raise ValueError(
                "environment='live' is not implemented yet -- this system is research-first "
                "and must not be pointed at live trading."
            )
        return value


def _read_yaml(path: Path) -> dict[str, Any]:
    if not path.is_file():
        raise FileNotFoundError(f"Config file not found: {path}")
    with path.open("r", encoding="utf-8") as handle:
        raw = yaml.safe_load(handle) or {}
    if not isinstance(raw, dict):
        raise ValueError(f"Config file {path} must contain a top-level mapping")
    return raw


def load_config(path: str | Path | None = None) -> AppConfig:
    """Load and validate ``AppConfig`` from a YAML file.

    Resolution order for the path: the explicit ``path`` argument, then the
    ``NIFTY_CONFIG_PATH`` environment variable, then
    ``configs/config.yaml`` at the repository root.
    """
    resolved = Path(path) if path is not None else Path(
        os.environ.get("NIFTY_CONFIG_PATH", _DEFAULT_CONFIG_PATH)
    )
    raw = _read_yaml(resolved)
    return AppConfig.model_validate(raw)
