"""Hourly Solana paper-trading bot: volatility-aware momentum rotation.

Every few bars the bot ranks the seven assets by recent momentum divided
by realised volatility, holds only the strongest few, and scales total
exposure down when the broad tape is falling.  Cash is a position: in a
falling market sitting partly in cash is how this beats buy-and-hold,
while in a rising market concentrating in the leaders is.
"""

import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "vendor"))
import makefun_bars

HISTORY = {}
LAST_REBALANCE = [-100]
REBALANCE_EVERY = 6
MAX_NAMES = 3
MAX_WEIGHT = 0.25
MIN_TRADE_FRACTION = 0.06


def log_returns(closes):
    out = []
    for i in range(1, len(closes)):
        if closes[i - 1] > 0 and closes[i] > 0:
            out.append(math.log(closes[i] / closes[i - 1]))
    return out


def stdev(values):
    if len(values) < 2:
        return 0.0
    mean = sum(values) / len(values)
    return math.sqrt(sum((v - mean) ** 2 for v in values) / (len(values) - 1))


def ema(closes, span):
    if not closes:
        return 0.0
    alpha = 2.0 / (span + 1.0)
    value = closes[0]
    for price in closes[1:]:
        value += alpha * (price - value)
    return value


def score(closes):
    """Momentum over two horizons, penalised by hourly volatility."""
    if len(closes) < 8:
        return None
    window = closes[-25:]
    fast = min(6, len(window) - 1)
    mom_fast = math.log(closes[-1] / closes[-1 - fast])
    mom_slow = math.log(closes[-1] / window[0])
    trend = math.log(ema(window, 6) / ema(window, 18))
    vol = stdev(log_returns(window)) + 0.002
    return (0.45 * mom_fast + 0.40 * mom_slow + 0.60 * trend) / (vol * 5.0)


def target_weights():
    scored = []
    for symbol, closes in HISTORY.items():
        value = score(closes)
        if value is not None:
            scored.append((value, symbol))
    if not scored:
        return {}
    scored.sort(reverse=True)
    median = sorted(v for v, _ in scored)[len(scored) // 2]
    # Breadth gate: a falling tape earns a much smaller book.
    if median <= -0.35:
        exposure = 0.18
    elif median <= 0.0:
        exposure = 0.42
    elif median <= 0.35:
        exposure = 0.78
    else:
        exposure = 0.96
    picks = [(v, s) for v, s in scored[:MAX_NAMES] if v > 0.12]
    if not picks:
        # Nothing is trending up: keep a token book in the least-bad name
        # so the bot still participates if the tape turns.
        picks = scored[:1]
        exposure = min(exposure, 0.25)
    strength = sum(max(v, 0.05) for v, _ in picks)
    weights = {}
    for value, symbol in picks:
        weights[symbol] = min(MAX_WEIGHT,
                              exposure * max(value, 0.05) / strength)
    return weights


def on_batch(state, batch):
    for bar in batch["bars"]:
        HISTORY.setdefault(bar["symbol"], []).append(int(bar["c"]))
    if state.warming_up:
        return []
    seq = state.seq - state.warmup_bars
    if seq - LAST_REBALANCE[0] < REBALANCE_EVERY:
        return []
    weights = target_weights()
    if not weights and not state.positions:
        return []
    LAST_REBALANCE[0] = seq
    equity = max(state.equity, 1)
    orders = []
    # Sells first: exits and trims free the book before new buys are sized
    # against the cash already on hand.
    for symbol, holding in sorted(state.positions.items()):
        current = state.value(symbol, holding.qty) / equity
        target = weights.get(symbol, 0.0)
        if current - target > MIN_TRADE_FRACTION and holding.qty > 0:
            fraction = min(1.0, (current - target) / current)
            qty = int(holding.qty * fraction)
            if qty > 0:
                orders.append({"side": "sell", "symbol": symbol, "qty": qty,
                               "max_slippage_bps": 250})
    cash = state.cash
    for symbol, target in sorted(weights.items(),
                                 key=lambda item: -item[1]):
        held = state.positions.get(symbol)
        current = (state.value(symbol, held.qty) / equity) if held else 0.0
        gap = target - current
        if gap <= MIN_TRADE_FRACTION:
            continue
        spend = int(min(gap * equity, cash * 0.98,
                        state.weight_room(symbol)))
        if spend >= 2_000_000:
            orders.append({"side": "buy", "symbol": symbol,
                           "notional_quote_units": spend,
                           "max_slippage_bps": 250})
            cash -= spend
    return orders[:16]


if __name__ == "__main__":
    makefun_bars.run(on_batch)
