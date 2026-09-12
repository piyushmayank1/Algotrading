# Data Dictionary

## Status

No data ingestion pipeline is implemented yet — `app.data` is currently
an empty placeholder package. This document defines the **planned**
schemas that `app.data` will produce, so downstream modules (indicators,
volatility, options, regime) can be designed against a stable contract
before the ingestion code exists.

All timestamps are timezone-aware and stored in UTC internally;
NIFTY/NSE trading-day fields are IST (`Asia/Kolkata`) calendar dates.

## 1. `ohlcv_bars` — NIFTY 50 index daily/intraday bars

| Column      | Type              | Description                                      |
|-------------|-------------------|---------------------------------------------------|
| `symbol`    | `str`             | Instrument symbol, e.g. `"NIFTY50"`.               |
| `timestamp` | `datetime` (UTC)  | Bar open time.                                     |
| `interval`  | `str`             | Bar size, e.g. `"1d"`, `"5m"`.                     |
| `open`      | `float`           | Open price.                                        |
| `high`      | `float`           | High price.                                        |
| `low`       | `float`           | Low price.                                         |
| `close`     | `float`           | Close price.                                       |
| `volume`    | `int`             | Traded volume (0 for the cash index itself).       |

Invariants a valid row must satisfy: `low <= open, close <= high` and
`low <= high`; `volume >= 0`.

## 2. `options_chain` — NIFTY options snapshot

| Column           | Type              | Description                                             |
|------------------|-------------------|-----------------------------------------------------------|
| `underlying`     | `str`             | `"NIFTY50"`.                                               |
| `expiry`         | `date`            | Contract expiry date.                                      |
| `strike`         | `float`           | Strike price.                                               |
| `option_type`    | `Literal["CE","PE"]` | Call or put.                                             |
| `timestamp`      | `datetime` (UTC)  | Snapshot time.                                              |
| `ltp`            | `float`           | Last traded price.                                          |
| `bid`            | `float`           | Best bid.                                                    |
| `ask`            | `float`           | Best ask.                                                    |
| `iv`             | `float`           | Implied volatility (decimal, e.g. `0.14` = 14%).             |
| `open_interest`  | `int`             | Open interest, in contracts.                                 |
| `volume`         | `int`             | Traded volume for the session.                                |
| `underlying_ltp` | `float`           | Underlying (NIFTY 50) last traded price at `timestamp`.       |

Greeks (`delta`, `gamma`, `theta`, `vega`, `rho`) are **not** stored in
raw chain data — they are computed by `app.options` from the fields above
plus config (risk-free rate, dividend yield), so they always reflect the
current pricing model rather than a stale broker-provided value.

## 3. `instruments` — instrument reference/metadata

| Column          | Type    | Description                                      |
|-----------------|---------|---------------------------------------------------|
| `symbol`        | `str`   | Unique instrument symbol.                          |
| `exchange`      | `str`   | e.g. `"NSE"`.                                       |
| `instrument_type` | `Literal["INDEX","OPTION"]` | Instrument kind.                 |
| `lot_size`      | `int`   | Exchange-defined lot size (options only).           |
| `tick_size`     | `float` | Minimum price movement.                             |

## What is explicitly *not* data

Capital, risk limits, indicator periods, IV lookbacks, strategy
thresholds, transaction costs, slippage, and Monte Carlo settings are
**configuration**, not data — they live in `configs/config.yaml` /
`app.config`, never in a database table or a hard-coded constant inside
`app.data` or any module that consumes it.

## Look-ahead / leakage rule

Any function in `app.data` that returns a time series must only return
rows with `timestamp <= as_of`, where `as_of` is an explicit parameter.
There is no "give me the latest data" default that could silently leak
future bars into a backtest — every caller must state the point in time
it is observing from.
