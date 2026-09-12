"""NIFTY options research and strategy-selection system.

This package is organized as a strict pipeline of layers:

    data -> indicators/volatility/regime -> options -> strategies -> risk
        -> backtest/portfolio/analytics -> api

Rules that apply across every subpackage:
  * No look-ahead bias and no future data leakage.
  * No hard-coded strikes or capital anywhere in strategy/risk code -- all
    tunables live in ``app.config`` and ``configs/config.yaml``.
  * Broker/execution code is never mixed with research or strategy logic.
  * The strategy engine must be runnable end-to-end on historical data with
    no broker connection.
"""

__version__ = "0.1.0"
