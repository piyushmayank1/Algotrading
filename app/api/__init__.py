"""FastAPI application layer.

Exposes research/config results over HTTP. Must never contain broker
order-routing or live-trading logic -- this layer only ever reads results
produced by the research/backtest layers below it. Run with:

    uvicorn app.api.main:app --reload
"""
