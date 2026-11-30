"""Chronological walk-forward validation for EMA research signals; never trades."""
from __future__ import annotations
import math
import pandas as pd


def run_walk_forward(rates, *, fast=20, slow=50, folds=5, point=0.00001,
                     slippage_points=0.0, commission_pct_per_side=0.0):
    if not (2 <= fast < slow <= 300):
        raise ValueError("Require 2 <= fast < slow <= 300.")
    if not (2 <= folds <= 10):
        raise ValueError("folds must be between 2 and 10.")
    if not math.isfinite(point) or point <= 0:
        raise ValueError("point must be positive and finite.")
    if not (0 <= slippage_points <= 10000 and 0 <= commission_pct_per_side <= 5):
        raise ValueError("Invalid transaction cost settings.")
    df = pd.DataFrame(rates).copy()
    if "close" not in df or len(df) < slow + folds * 20:
        raise ValueError(f"Need at least {slow + folds * 20} candles for {folds} folds.")
    df["close"] = pd.to_numeric(df["close"], errors="coerce")
    df = df.dropna(subset=["close"]).reset_index(drop=True)
    if len(df) < slow + folds * 20 or (df.close <= 0).any():
        raise ValueError("Insufficient valid positive close prices.")

    # Indicators are causal (EMA uses current/past closes only); positions are delayed one bar.
    df["fast"] = df.close.ewm(span=fast, adjust=False).mean()
    df["slow"] = df.close.ewm(span=slow, adjust=False).mean()
    df["target"] = (df.fast > df.slow).astype(int) - (df.fast < df.slow).astype(int)
    df["position"] = df.target.shift(1).fillna(0)
    df["market_return"] = df.close.pct_change().fillna(0)
    if "spread" in df:
        spread = pd.to_numeric(df.spread, errors="coerce").fillna(0).clip(lower=0) * point / df.close
        spread_source = "historical MT5 spread column"
    else:
        spread = pd.Series(0.0, index=df.index)
        spread_source = "not available; treated as zero"
    changes = df.position.diff().abs().fillna(df.position.abs())
    df["net_return"] = (df.position * df.market_return
        - spread * changes
        - (slippage_points * point / df.close) * changes
        - (commission_pct_per_side / 100.0) * changes)

    # Keep an initial warm-up section out of evaluation; divide remaining chronology evenly.
    evaluation_start = slow
    chunk = (len(df) - evaluation_start) // folds
    results = []
    for i in range(folds):
        start = evaluation_start + i * chunk
        end = evaluation_start + (i + 1) * chunk if i < folds - 1 else len(df)
        sample = df.iloc[start:end]
        equity = (1 + sample.net_return).cumprod()
        peak = equity.cummax()
        dd = equity / peak - 1
        std = float(sample.net_return.std(ddof=1)) if len(sample) > 1 else 0.0
        sharpe = float(sample.net_return.mean()) / std * math.sqrt(252) if std > 0 else 0.0
        results.append({
            "fold": i + 1, "start_index": int(start), "end_index_exclusive": int(end),
            "bars": int(len(sample)),
            "return_pct": round((float(equity.iloc[-1]) - 1) * 100, 4),
            "max_drawdown_pct": round(float(dd.min()) * 100, 4),
            "position_changes": int((changes.iloc[start:end] > 0).sum()),
            "sharpe_proxy": round(sharpe, 3),
        })
    returns = [x["return_pct"] for x in results]
    return {
        "method": "chronological walk-forward; fixed EMA parameters; initial warm-up excluded",
        "bars": int(len(df)), "evaluation_bars": int(len(df) - evaluation_start),
        "fast_ema": fast, "slow_ema": slow, "folds": results,
        "positive_folds": sum(x > 0 for x in returns),
        "mean_fold_return_pct": round(sum(returns) / len(returns), 4),
        "spread_cost_used": spread_source, "slippage_points": float(slippage_points),
        "commission_pct_per_side": float(commission_pct_per_side),
        "warning": "Research validation, not a profit guarantee. Parameters are not optimized per fold. No swaps, tick-level fills, lot sizing or market impact. Sharpe is a proxy."
    }
