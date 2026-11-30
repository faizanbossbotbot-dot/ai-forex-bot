# Position Sizing Preview
Read-only endpoint: `POST /api/position-size-preview`.
JSON fields: `symbol`, `side` (BUY/SELL), `entry`, `stop_loss`, `risk_percent`.
- Uses MT5 `order_calc_profit` for broker-specific 1-lot loss, rather than pip-value assumptions.
- Sizes against account equity, rounds volume DOWN to broker step and rejects values below broker minimum.
- Hard-caps this preview at 1% equity risk; checks stop geometry, broker stop distance and available margin when estimable.
- MT5 is shut down in a `finally` block. This endpoint never calls `order_send`.
Limitations: estimated loss excludes commissions, swaps, slippage and gaps; broker calculations may differ at execution. Preview only, not a trade approval.
