"""BTC trading bot for make.fun btc-race-24h-20261130-0200.

Long-only 1-minute-bar momentum scalper on cbBTC/USDC, speaking
agent-fun/bars-replay/v1 through the vendored SDK shim. Resubmit
(30 Nov 2026, builder session after the first submit): the submitted
entry (commit 24dcf1c6, dev PnL +$18.75, 38 trades, DD 1.61%) is
retuned with one change -- entry confirmation cf_buy 3 -> 7 -- after a
disciplined grid search on the published 24h dev window with the kit's
own grade-local. Everything else is the proven submitted bot.

Strategy (binary target, one tranche per bar toward it):
  * TARGET: 0 = flat, 1 = fully invested, driven by a blended momentum
    score, 0.5 * mom(10) + 0.5 * mom(30) in bps. The target flips to 1
    when the score stays above +30 bps for cf_buy consecutive bars, and
    to 0 when the sell score (same blend, 30-bar slow leg) stays below
    -40 bps for 5 bars. Hysteresis plus confirmation keeps the bot out
    of chop; the slow exit (dn -40, 5 bars) is what lets it ride the
    multi-hour ~1% swings instead of being shaken out of them.
  * SCALE-IN: the first 15 bars buy one $100 tranche per bar, no signal
    needed, so the bot is invested from the start. A 15-bar window with
    a 10-buy cap leaves spare bars if a fill is ever rejected.
  * TRANCHES: one tranche per bar toward the target: buys of $100,
    sells of about $105 of BTC. The sell quantity is rounded UP so its
    value never lands just under the minimum notional (a floored
    quantity valued a hair under it would make the harness read the
    sell as below-minimum and dump the whole position instead). The
    24h race lowers the minimum notional to $1, so a $100 tranche is
    far above the floor and the rounding margin is comfortable.
  * TAPER: in the last 120 bars the position cap steps down, and in
    the last 30 bars the bot unwinds one tranche per bar until flat,
    so a quiet window still ends with its tranches sold. Over a
    1,440-bar race the taper only bites in the final two hours,
    leaving the bot invested through the previous 22 hours. The
    longer unwind also keeps the bot out of the forced sale at the
    final close.
  * PHASE: both the dev window and the race window are 1,440 bars
    here, so the phase is read from hello.first_close_ms (the race
    starts 2026-11-30T22:03:00Z, the dev window 2026-11-28T21:48:00Z)
    and total_bars is 1,440 either way. Warm-up batches, if any,
    update the indicators but never place orders (state.warming_up).

Retuning history (all variants graded with the kit's grade-local on the
published 24h dev window; baseline = submitted entry):
  * Submitted entry: sell exit slowed right down (dn -20 -> -40 bps,
    cf_sell 3 -> 5) was the big win, +$11.49 -> +$18.53; unwind
    lengthened (hard_bars 15 -> 30, taper_bars 60 -> 120) gave
    +$18.53 -> +$18.75. Rejected then: slower momentum (kf 15 / ks
    60) -$1.92; finer $50 tranches +$10.23; faster entry (cf_buy 2)
    +$18.42; lower buy threshold (up 20 bps) +$8.11; dn -60 with
    cf_sell 6 +$14.82; hard_bars 45 +$18.48.
  * Resubmit grid (30 Nov, 15 variants, one change each): up 25
    +$8.71; dn -30 +$11.52 (faster exits chop the bot out of the
    big swings); bigger tranches ($150/$150) +$17.02 and sell-only
    $150 +$18.16; fewer scale-in buys (5) +$18.34 and none +$18.04
    (the 10-buy scale-in is load-bearing); shorter taper (60/20)
    +$18.66; kf 7, ks_sell 45 and ks_buy 20 all identical to baseline
    (+$18.75 -- the flips are set by the big moves, not the lookback).
  * Entry confirmation cf_buy is the one live dial: 2 -> +$18.42,
    3 -> +$18.75, 4 -> +$18.81, 5 -> +$19.02, 6 -> +$19.19,
    7 -> +$19.25, 8 -> +$19.25, 9 -> +$19.18, 10 -> +$19.10. A
    smooth rise to a flat peak at 7-8, then a fall: requiring 7
    consecutive bars above +30 bps filters the marginal entries
    without entering too late. The +$0.50 over baseline comes almost
    entirely from hour 13 of the dev window (+$0.50 there, +$0.01 in
    hours 15 and 20, zero elsewhere): one entry timed cleaner into
    that rally. cf_buy 7 is picked over 8 as the first point on the
    plateau -- same dev score, one bar less entry delay on the unseen
    race window.
  * Rejected in this round: a trailing-stop exit (exit on a pullback
    from the 60-bar peak, 40 bps / 60 bps, 2-bar confirmation)
    collapses the score (+$4.75 / +$11.79, 114 / 75 trades) -- the
    rallies' normal pullbacks exceed the trail, so the bot churns
    in and out and pays the fees; combined with cf_buy 4 it loses
    money outright (-$7.81). The slow momentum exit stays.

Final grade-local on the dev window (this file, cf_buy 7, verified
30 Nov 2026 after the fresh rewrite): net PnL +$19.251, 38 trades,
max drawdown 1.605%, Sharpe 0.0266, fees $1.528 -- above the dev gate
(PnL > $0) and the race bar (min 1 trade, max DD 25%). Dev-window note: the window ends almost flat (+0.15%) with a
58,282-60,859 range (about +/-2.2% around the open); the money sits
in hours 13, 15, 16 and 20 (about +$4.35 / +$10.99 / +$8.66 /
+$12.03), and the bot gives back in hours 14, 19, 21, 22, 23.

Why this shape for 24 hours instead of 4:
  * The 4h race needed at least 20 trades and every buy >= $100;
    the 24h race needs only 1 trade and buys >= $1, so the
    structural floor (10 scale-in buys + taper/unwind sells) is no
    longer load-bearing -- the bot can trade on signal alone and
    still clear the bar. The scale-in is kept anyway: on the dev
    window it puts the bot inside the big intraday swings early
    (hours 13, 15, 16, 20 each moved ~1%), and the sell signal
    exits on reversals.
  * A 24h window holds several independent ~1% swings, so a bot
    that flips in and out on short momentum captures more of them
    than a buy-and-hold bot, which nets about zero after fees. The
    momentum lookbacks stay short (10/30 bars) because the moves
    that pay are intraday bursts, not slow multi-hour drifts: the
    1-minute return stdev is only 6.8 bps, so a 30 bps threshold is
    a real move, not noise.
  * Drawdown control is the same binary target plus the taper:
    the bot is never more than fully invested, never leveraged,
    and the worst dev drawdown stays under 2%.

Everything is deterministic: no wall clock, no network, no
environment, no unseeded randomness. Indicators are plain floats
updated bar by bar; given the same bars the bot answers with the
same orders byte for byte.
"""

import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

SYMBOL = "CBBTC"

# --- tuned parameters (see the tuning notes in the docstring) -----------
PARAMS = {
    "kf": 10,               # fast momentum lookback (bars)
    "ks_buy": 30,           # slow momentum lookback, buy score (bars)
    "ks_sell": 30,          # slow momentum lookback, sell score (bars)
    "up": 30.0,             # buy-score threshold (bps) to flip target to 1
    "dn": -40.0,            # sell-score threshold (bps) to flip target to 0
    "cf_buy": 7,            # consecutive bars above `up` before flipping up
    "cf_sell": 5,           # consecutive bars below `dn` before flipping down
    "tranche_buy": 100.0,   # buy size per bar (USDC)
    "tranche_sell": 105.0,  # sell size per bar (USDC, rounded up in qty)
    "early_bars": 15,       # scale-in window at the start of the window
    "early_buys": 10,       # scale-in buys at most (one tranche per bar)
    "taper_bars": 120,      # soft taper: cap steps down over the last bars
    "hard_bars": 30,        # hard unwind: one tranche per bar to flat
    "max_slippage_bps": 500,
}

# 24h race: minimum notional is $1 (1,000,000 quote units).
MIN_NOTIONAL = 1_000_000

# First close of the race window: the race starts 2026-11-30T22:03:00Z,
# so its first bar closes one minute later. Anything at or after the
# race start is the 1,440-bar race; earlier is the 1,440-bar dev
# window (2026-11-28T21:48:00Z).
RACE_START_MS = 1796076180000
DEV_BARS = 1440
RACE_BARS = 1440


class RaceBot:
    """One bot instance: closes, signal runs and the binary target."""

    def __init__(self, params=None):
        self.p = dict(PARAMS)
        if params:
            self.p.update(params)
        self.closes = []          # close prices in USD (float)
        self.target = 0.0         # binary target: 0.0 flat, 1.0 invested
        self.up_run = 0           # consecutive bars with buy score > up
        self.dn_run = 0           # consecutive bars with sell score < dn
        self.early_buys = 0       # scale-in buys decided so far
        self.total_bars = DEV_BARS
        self.warmup_bars = 0

    def on_hello(self, state):
        first_close = state.hello.get("first_close_ms", 0)
        self.total_bars = RACE_BARS if first_close >= RACE_START_MS else DEV_BARS
        self.warmup_bars = state.warmup_bars

    def _mom_bps(self, bars):
        """Return over the last `bars` closes, in bps (0 if too short)."""
        n = len(self.closes)
        k = min(bars, n - 1)
        if k <= 0:
            return 0.0
        return (self.closes[-1] - self.closes[-1 - k]) / self.closes[-1 - k] * 10000.0

    def _sell_qty(self, price, qty_held):
        """One sell tranche in base units, rounded UP to ~$105 of BTC.

        Rounding up matters: a floored quantity can value a hair under
        the minimum notional, which the harness reads as a
        below-minimum sell and the bot would answer by dumping the
        whole position instead. With a $1 minimum in this race the
        margin is wide, but the rounding is kept as cheap insurance.
        """
        qty = math.ceil(self.p["tranche_sell"] / price * 1e8)
        return min(qty, qty_held)

    def on_batch(self, state, batch):
        # Ignore batches that carry no bar for our symbol (a gap minute):
        # the indicators must advance only on real closes.
        bars = [b for b in batch.get("bars", []) if b.get("symbol") == SYMBOL]
        if not bars:
            return []
        close = state.close(SYMBOL)
        if close is None:
            return []
        close_usd = close / 1e5
        self.closes.append(close_usd)
        p = self.p

        # Scored-bar index: warm-up bars, if any, count as history but
        # are not part of the scored window.
        k = len(self.closes) - 1 - self.warmup_bars
        if state.warming_up:
            return []
        if k < 0:
            return []

        holding = state.positions.get(SYMBOL)
        qty = holding.qty if holding is not None else 0
        price = close_usd
        equity = state.equity / 1e6
        cash = state.cash / 1e6
        pos_val = qty * price / 1e8
        cur = pos_val / equity if equity > 0 else 0.0

        # --- signal: blended momentum with confirmation runs -----------
        buy_score = 0.5 * self._mom_bps(p["kf"]) + 0.5 * self._mom_bps(p["ks_buy"])
        sell_score = 0.5 * self._mom_bps(p["kf"]) + 0.5 * self._mom_bps(p["ks_sell"])
        if buy_score > p["up"]:
            self.up_run += 1
            self.dn_run = 0
        elif sell_score < p["dn"]:
            self.dn_run += 1
            self.up_run = 0
        else:
            self.up_run = 0
            self.dn_run = 0
        if self.up_run >= p["cf_buy"]:
            self.target = 1.0
        elif self.dn_run >= p["cf_sell"]:
            self.target = 0.0
        target = self.target

        bars_left = self.total_bars - 1 - k
        if bars_left < 0:
            # More bars arrived than the phase promised: stay fully
            # unwound rather than letting a negative count drive the
            # taper arithmetic.
            bars_left = 0

        # --- scale-in: one $100 tranche per bar at the start ------------
        if k < p["early_bars"] and self.early_buys < p["early_buys"]:
            if cash >= p["tranche_buy"] and cur < 1.0:
                size = min(p["tranche_buy"], cash)
                self.early_buys += 1
                return [{"side": "buy", "symbol": SYMBOL,
                         "notional_quote_units": int(size * 1e6),
                         "max_slippage_bps": p["max_slippage_bps"]}]
            target = 1.0

        # --- soft taper over the last 120 bars --------------------------
        if bars_left < p["taper_bars"]:
            cap_usd = p["tranche_buy"] * ((bars_left + 5) // 6)
            target = min(target, cap_usd / equity if equity > 0 else 0.0)

        # --- hard unwind over the last 30 bars: one tranche per bar -----
        if bars_left < p["hard_bars"] and qty > 0:
            sell_qty = self._sell_qty(price, qty)
            if sell_qty <= 0:
                return []
            if sell_qty * price / 1e8 < 100:
                # Only the remainder is left and it is under $100:
                # empty the position (the one sell the rules allow).
                return [{"side": "sell", "symbol": SYMBOL, "qty": qty,
                         "max_slippage_bps": p["max_slippage_bps"]}]
            return [{"side": "sell", "symbol": SYMBOL, "qty": sell_qty,
                     "max_slippage_bps": p["max_slippage_bps"]}]

        # --- one tranche per bar toward the target ----------------------
        diff = target - cur
        if abs(diff) * equity < p["tranche_buy"] * 0.999:
            return []
        if diff > 0:
            size = min(p["tranche_buy"], diff * equity, cash)
            if size < 100:
                return []
            return [{"side": "buy", "symbol": SYMBOL,
                     "notional_quote_units": int(size * 1e6),
                     "max_slippage_bps": p["max_slippage_bps"]}]
        sell_qty = self._sell_qty(price, qty)
        if sell_qty <= 0:
            return []
        if sell_qty * price / 1e8 < 100:
            return [{"side": "sell", "symbol": SYMBOL, "qty": qty,
                     "max_slippage_bps": p["max_slippage_bps"]}]
        return [{"side": "sell", "symbol": SYMBOL, "qty": sell_qty,
                 "max_slippage_bps": p["max_slippage_bps"]}]


_BOT = RaceBot()


def on_batch(state, batch):
    return _BOT.on_batch(state, batch)


def on_hello(state):
    _BOT.on_hello(state)


if __name__ == "__main__":
    makefun_bars.run(on_batch, on_hello=on_hello)
