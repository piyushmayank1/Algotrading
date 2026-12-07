# Strategy Engine (contract for a later phase)

## Status

No strategy is implemented yet. `app.strategies` currently contains only
a placeholder package. This document specifies the contract any strategy
added in a later phase must satisfy, so that phase can be reviewed against
an agreed design rather than invented ad hoc.

## Inputs

A strategy function receives, for a single point in time (`as_of`):

- Regime classification from `app.regime`.
- Volatility analytics from `app.volatility` (HV, IV rank/percentile,
  term structure).
- Options chain analytics from `app.options` (pricing, Greeks, payoff).
- The validated `AppConfig` (for `strategy_thresholds` and any other
  section it needs — never raw numeric literals).

A strategy must **not** accept a broker connection, an order-routing
client, or any live-execution object. It must be callable with only
historical data and config, so it can run unmodified inside `app.backtest`
with no broker present.

## Output: a trade proposal, or none

A strategy call produces either:

- A **trade proposal** describing the intended structure (legs, strikes,
  expiry, direction, and an explanation), or
- **`NO TRADE`**, which is a first-class, valid, and expected outcome —
  not an error, and not something the engine should try to avoid
  returning.

A trade proposal is not itself permission to trade — it is only a
proposal. It always passes through `app.risk` (see `docs/risk_engine.md`)
before it can become an actual (backtested or live) order.

## Explainability requirement

Every strategy decision — including a `NO TRADE` decision — must carry a
human-readable explanation of *why*: which regime/volatility/threshold
conditions were checked, which passed, which failed. This explanation is
what gets logged (see `app.utils.logging_config`) and is what a reviewer
or trader inspects to trust or challenge the decision. A strategy that
returns a bare proposal or rejection with no reasoning does not meet this
contract.

## No hard-coded strikes or thresholds

Strike selection must be derived from the current options chain and
config-driven rules (e.g. "closest strike to X delta", where X comes from
`strategy_thresholds`) — never a literal strike price in code. Every
threshold a strategy checks (IV rank cutoffs, trend-strength cutoffs,
etc.) must be a named field read from `AppConfig.strategy_thresholds`
(or a new, equally explicit config section), so changing behavior means
editing `configs/config.yaml`, not the strategy's source code.

## No look-ahead bias

A strategy may only use data with `timestamp <= as_of`. Because
`app.data` (per `docs/data_dictionary.md`) requires an explicit `as_of` on
every time-series query, a strategy that is only ever handed data through
that interface cannot see the future by construction — but this remains
the strategy author's responsibility to preserve when a later phase adds
any caching or precomputation.

## Relationship to risk and backtesting

- `app.risk` decides whether a proposal is allowed to become a trade; a
  strategy must never bypass it, and must never assume its own proposal
  will be accepted.
- `app.backtest` is what actually calls strategies over historical time,
  in order, applying transaction costs and slippage from `app.config` to
  every accepted trade.
