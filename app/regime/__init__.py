"""Market regime detection.

Classifies NIFTY market state (e.g. trending, range-bound, high-volatility,
low-volatility) using outputs from ``app.indicators`` and
``app.volatility``. Regime detection informs strategy selection but makes
no decisions about which strategy to run or whether to trade.
"""
