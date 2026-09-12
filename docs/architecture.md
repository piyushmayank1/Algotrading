# Architecture

## Purpose and scope

This document describes the architecture established in the scaffolding
phase of the project: package layout, layering rules, configuration,
logging, and testing conventions. It does **not** describe any strategy,
strike-selection, or execution logic — none exists yet.

## Layered design

The system is a strict pipeline. Each layer may depend only on the layers
listed before it; a layer must never import from a layer that comes after
it in this list.

```
1. data          -- market data access (OHLCV, options chain, instruments)
2. indicators    -- technical indicators computed from data
3. volatility    -- historical/implied volatility analytics
4. regime        -- market regime classification (uses indicators + volatility)
5. options       -- options pricing, Greeks, payoff, chain analytics
6. strategies    -- strategy + strike selection (uses 1-5 and app.config)
7. risk          -- risk engine (validates every proposal from strategies)
8. backtest      -- replays 1-7 over historical data with costs/slippage
9. portfolio     -- aggregate exposure and P&L across positions
10. analytics    -- Monte Carlo and statistical research
11. api          -- future FastAPI layer exposing research/backtest results
```

`app.config` and `app.utils` are cross-cutting: every layer may depend on
them, and they depend on nothing else in `app`.

## The five concerns, kept separate

Per the project's architectural rule, these are always separate and never
mixed in one module:

1. **Data** (`app.data`) — retrieval, validation, caching, persistence.
2. **Research calculations** (`app.indicators`, `app.volatility`,
   `app.regime`, `app.options`, `app.analytics`) — pure functions of data
   and configuration; no side effects beyond logging.
3. **Strategy logic** (`app.strategies`) — decides what (if anything) to
   trade, using research outputs and `app.config` thresholds only.
4. **Risk management** (`app.risk`) — validates or rejects every proposal
   from the strategy layer against portfolio-wide limits.
5. **Execution** (broker/order-routing) — does not exist in this codebase
   yet, and when it is added it will live behind its own boundary, never
   inside `app.strategies` or `app.risk`.

**Broker API code must never be mixed with strategy logic.** The strategy
engine (and everything below it in the pipeline) must be able to run
end-to-end against historical data with no broker connection at all —
this is what makes backtesting and research possible without touching a
live account.

## Configuration (`app.config`)

`app.config.settings.AppConfig` is a Pydantic model tree that is the only
source of trade-affecting numbers: capital, risk limits, indicator
periods, IV lookbacks, strategy thresholds, transaction costs, slippage,
and Monte Carlo settings. It is loaded from `configs/config.yaml` via
`app.config.load_config()`.

Rules:
- Strategy, risk, and backtest code read values from an `AppConfig`
  instance; they never embed numeric literals for these values.
- Unknown keys in `config.yaml` fail validation loudly (`extra="forbid"`)
  instead of being silently ignored.
- `environment` must be `research` or `paper`; `live` is rejected by a
  validator so the system cannot accidentally be pointed at live trading.
- Secrets (e.g. the database password) are not required to be committed —
  `DatabaseConfig` falls back to the `NIFTY_DB_PASSWORD` environment
  variable when `config.yaml` leaves the password blank.

## Logging (`app.utils.logging_config`)

`get_logger(name)` returns a standard `logging.Logger` writing single-line
JSON to stdout, via `configure_logging()` (idempotent — safe to trigger
from multiple modules). Every major engine added in later phases is
expected to log, at minimum:

- input validation results,
- the calculation performed and its inputs,
- warnings (e.g. missing/degraded data, borderline conditions),
- rejected trades ("NO TRADE" decisions) with the reason,
- errors, with exception info.

Passing `extra={...}` attaches structured fields (symbol, strategy_id,
rejection_reason, etc.) to the JSON line without string formatting.

## Testing

`pytest` is configured in `pyproject.toml` (`testpaths = ["tests"]`).
`tests/conftest.py` provides deterministic fixtures (fixed config YAML,
a fixed OHLCV series) with no randomness, network, or database access, so
tests are reproducible. Every module added in a later phase must ship
with unit tests that follow this pattern.

## Why no strategy code yet

This phase deliberately stops at architecture, configuration, logging,
and testing. Strategy selection, strike selection, and risk-check logic
are substantial and are built in later phases on top of this foundation,
so that each piece can be reviewed and tested independently rather than
delivered as one large, unverifiable change.
