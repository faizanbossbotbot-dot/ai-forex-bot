
from .trend_following import analyze as trend_following
from .rsi_mean_reversion import analyze as rsi_mean_reversion
from .support_resistance import analyze as support_resistance
from .breakout_retest import analyze as breakout_retest
from .market_structure import analyze as market_structure
from .liquidity_sweep import analyze as liquidity_sweep
from .ema_pullback import analyze as ema_pullback

STRATEGIES = {
    "trend_following": trend_following,
    "rsi_mean_reversion": rsi_mean_reversion,
    "support_resistance": support_resistance,
    "breakout_retest": breakout_retest,
    "market_structure": market_structure,
    "liquidity_sweep": liquidity_sweep,
    "ema_pullback": ema_pullback,
}
