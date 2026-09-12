# Risk Engine (contract for a later phase)

## Status

No risk-check logic is implemented yet. `app.risk` currently contains
only a placeholder package. This document specifies the contract the risk
engine must satisfy once it is built, and the guarantee every other
module can rely on: **no trade reaches execution or a backtest fill
without passing through this engine.**

## Mandatory checkpoint

`app.strategies` may only ever produce a *proposal*. Turning a proposal
into a trade — in `app.backtest` or, in a future live-trading phase,
anywhere else — requires an explicit, successful check from `app.risk`.
There is no code path, present or future, that is allowed to skip this
check "for convenience" or "because it's just a backtest."

## Checks the engine performs

Driven entirely by `AppConfig.risk_limits` (never hard-coded):

1. **Trade-level risk** — the capital at risk on the proposed trade must
   not exceed `max_trade_risk_pct` of `capital.total_capital`.
2. **Portfolio-level risk** — aggregate capital at risk across the
   proposed trade plus all currently open positions must not exceed
   `max_portfolio_risk_pct`.
3. **Drawdown limit** — if realized + mark-to-market drawdown from the
   equity high-water mark has already breached `max_drawdown_pct`, no new
   trade is approved until the condition clears per the system's rules.
4. **Monthly loss limit** — if cumulative losses in the current calendar
   month have breached `monthly_loss_limit_pct`, no new trade is approved
   for the remainder of that month.

Position sizing (when a trade is approved) is likewise computed from
`risk_limits` and `capital`, not from a literal contract/lot count in
strategy or risk code.

## Output: approval or rejection, always explained

The engine returns either:

- **Approved**, with the (possibly size-adjusted) trade that may proceed, or
- **Rejected** — a `NO TRADE` outcome — with the specific limit that was
  breached and the numbers involved (e.g. "portfolio risk would be 7.2%,
  limit is 6.0%").

A rejection is a normal, successful evaluation of the risk engine, not a
failure of the system. Every rejection is logged (`app.utils.logging_config`)
at the point of rejection, with enough structured context to reconstruct
why, after the fact, without re-running the check.

## What the risk engine does not do

- It does not decide *what* to trade — that is `app.strategies`.
- It does not talk to a broker — it only evaluates a proposal against
  configured limits and current portfolio state.
- It does not have an override or bypass flag. If a future phase needs
  different behavior, that means changing `configs/config.yaml`, not
  adding a way around the check.

## Testability

Because the engine is a pure function of (proposal, current portfolio
state, `AppConfig.risk_limits`), it must be fully testable with
deterministic fixtures — no live account, no broker, no network — the
same way `tests/conftest.py` already provides deterministic config and
market-data fixtures for this phase's smoke tests.
