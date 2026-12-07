"""Strategy selection and strike selection.

Strategy logic consumes regime, volatility, and options analytics plus
values from ``app.config`` to decide what (if anything) to trade and which
strikes to use. It must be runnable entirely on historical data, with no
broker connection, and every decision it makes must be explainable.

No strategy logic is implemented in this phase -- this subpackage
currently only holds the architectural placeholder.
"""
