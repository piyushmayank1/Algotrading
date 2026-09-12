"""Risk management engine.

Position sizing, trade-level and portfolio-level risk checks, drawdown
limits, and monthly loss-limit enforcement, all driven by
``app.config`` (never hard-coded).

Every proposed trade from ``app.strategies`` must pass through this engine
before it can be considered valid. Rejecting a trade -- "NO TRADE" -- is a
valid and expected outcome, not an error.
"""
