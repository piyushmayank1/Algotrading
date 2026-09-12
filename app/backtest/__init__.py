"""Backtesting engine.

Replays historical data through the indicator/volatility/regime, options,
strategy, and risk layers in strict time order. Must include realistic
transaction costs and slippage (from ``app.config``) and must never allow
look-ahead bias or future data leakage.
"""
