# Algotrading — NIFTY Options Research System

A modular, research-first Python system for NIFTY 50 market data,
technical indicators, volatility analysis, market regime detection,
options analytics, strategy selection, strike selection, risk management,
backtesting, Monte Carlo simulation, and portfolio analytics — built
toward eventual live trading, but never defaulting to it.

## Project status

**Phase: architecture + minimal backend.** No trading strategy, strike
selection, or execution logic has been implemented yet. What exists is
the package structure, configuration system, structured logging, testing
framework, documentation, and a minimal read-only FastAPI backend
(health check + redacted config) that every later phase builds on. There
is no frontend yet. See `docs/architecture.md` for the full design.

## Development rules

These are non-negotiable across every phase of this project:

1. No look-ahead bias.
2. No future data leakage.
3. No hard-coded strikes.
4. No hard-coded capital.
5. No automatic live trading.
6. Every strategy decision must be explainable.
7. Every trade must pass through the risk engine.
8. "NO TRADE" is a valid outcome.
9. Backtesting must include realistic transaction costs and slippage.
10. Production code must be modular and testable.

## Architecture at a glance

```
data -> indicators/volatility/regime -> options -> strategies -> risk -> backtest/portfolio/analytics -> api
```

Each stage only depends on the stages before it. Broker/execution code is
never mixed with research or strategy logic — the strategy engine must be
able to run end-to-end on historical data with no broker connection. See
`docs/architecture.md` for details.

## Project layout

```
app/
  config/       # Typed config models + YAML loader (app.config.load_config)
  data/         # Market data access layer (OHLCV, options chain, instruments)
  indicators/   # Technical indicators (pure functions on price data)
  volatility/   # Historical/implied volatility analytics
  regime/       # Market regime detection
  options/      # Options pricing, Greeks, payoff, chain analytics
  strategies/   # Strategy + strike selection (not implemented yet)
  risk/         # Risk engine: every trade must pass through this
  backtest/     # Backtesting engine (realistic costs + slippage)
  portfolio/    # Portfolio-level analytics
  analytics/    # Monte Carlo + statistical research utilities
  api/          # FastAPI layer: GET /health, GET /config (minimal, read-only)
  utils/        # Structured logging and shared helpers
configs/
  config.yaml   # Single source of truth for every tunable parameter
data/
  raw/          # Raw market data (gitignored)
  processed/    # Derived/cached datasets (gitignored)
docs/           # Architecture and engine documentation
notebooks/      # Research notebooks
scripts/        # One-off/dev scripts (incl. install_python.sh, install_node.sh)
tests/          # pytest suite, deterministic fixtures in conftest.py
```

## Getting started

Requires Python 3.12+.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

Run the test suite:

```bash
pytest
```

Lint and type-check:

```bash
ruff check .
mypy app
```

## Backend

Start the FastAPI backend (requires `pip install -e ".[dev]"` above to
have been run first):

```bash
uvicorn app.api.main:app --reload --host 0.0.0.0 --port 8000
# or:
./scripts/run_backend.sh
```

Then visit `http://localhost:8000/docs` for interactive API docs, or:

```bash
curl http://localhost:8000/health
curl http://localhost:8000/config
```

`GET /health` is a liveness check. `GET /config` returns the active,
validated configuration with the database password redacted — it never
exposes secrets. Both are read-only; there is no endpoint that places a
trade or talks to a broker.

## Frontend

Not implemented yet. `app/api` currently only serves JSON (no UI); when a
frontend is added, this section will document how to install and start
it alongside the backend above.

## Configuration

All trade-affecting parameters (capital, risk limits, indicator periods,
IV lookbacks, strategy thresholds, transaction costs, slippage, Monte
Carlo settings) live in `configs/config.yaml` and are loaded through
`app.config.load_config()` into a validated `AppConfig` (Pydantic). Code
must never hard-code these values — see `docs/architecture.md` and
`docs/risk_engine.md`.

The database password is intentionally left blank in `config.yaml`; set it
via the `NIFTY_DB_PASSWORD` environment variable instead. To point at a
different config file, set `NIFTY_CONFIG_PATH`.

`environment` in `config.yaml` must be `research` or `paper` —
`AppConfig` rejects `live` until live trading is deliberately implemented
in a later phase.

## Documentation

- [`docs/architecture.md`](docs/architecture.md) — layered design, module
  responsibilities, dependency rules.
- [`docs/data_dictionary.md`](docs/data_dictionary.md) — planned data
  schemas for OHLCV, options chain, and instrument metadata.
- [`docs/strategy_engine.md`](docs/strategy_engine.md) — the contract
  future strategy modules must satisfy.
- [`docs/risk_engine.md`](docs/risk_engine.md) — the contract every
  proposed trade must pass through before it can execute.

## Setup scripts

`scripts/install_python.sh` and `scripts/install_node.sh` install Python
3 / Node.js and add them to `PATH` on Linux and macOS — useful for setting
up a fresh development machine.
