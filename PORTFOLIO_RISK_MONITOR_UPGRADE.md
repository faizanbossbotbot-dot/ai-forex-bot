# Portfolio Risk Monitor Upgrade

Dashboard section: **Portfolio Risk Monitor · Read Only**. API: `GET /api/portfolio-risk`.
- Reads open MT5 positions and account equity.
- Estimates loss from each open position's entry to its current stop-loss using broker `order_calc_profit`.
- Flags missing, invalid, or unavailable stop risk as UNKNOWN; it is excluded from the known-risk sum and the report says the total is incomplete.
- Shows floating P/L and alerts when known stop-loss risk exceeds 1% of equity.
- Always shuts down the MT5 connection in a `finally` block.
- No order_send, order modification, or close-position calls.

Limitations: this is a current snapshot, not a guarantee of maximum loss. Gaps, slippage, commissions, swaps, partial fills and broker execution can change realized results.
