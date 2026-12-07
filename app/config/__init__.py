"""Typed configuration models and loaders.

This is the single source of truth for every tunable parameter in the
system: capital, risk limits, indicator periods, IV lookbacks, strategy
thresholds, transaction costs, slippage, and Monte Carlo settings.

Strategy, risk, and backtest code must read values from here rather than
hard-coding thresholds, strikes, or capital amounts.
"""

from app.config.settings import AppConfig, load_config

__all__ = ["AppConfig", "load_config"]
