"""Market data access layer.

Responsible for retrieving, validating, caching, and persisting historical
and reference data: NIFTY 50 OHLCV, options chains, and instrument
metadata.

This subpackage contains only data retrieval/storage code. It must never
contain strategy logic, risk logic, or broker order-routing code.
"""
