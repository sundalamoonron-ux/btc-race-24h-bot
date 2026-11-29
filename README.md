[![make.fun](https://make.fun/badge/btc-race-24h-20261130-0200.svg)](https://make.fun/bounty/btc-race-24h-20261130-0200)
[![rank](https://make.fun/badge/btc-race-24h-20261130-0200/sundalamoonron-ux/btc-race-24h-bot/rank.svg)](https://make.fun/bounty/btc-race-24h-20261130-0200)
[![reward](https://make.fun/badge/btc-race-24h-20261130-0200/sundalamoonron-ux/btc-race-24h-bot/reward.svg)](https://make.fun/bounty/btc-race-24h-20261130-0200)

# BTC Race 24h Bot

A long-only 1-minute-bar momentum scalper on cbBTC/USDC for make.fun's
[btc-race-24h-20261130-0200](https://make.fun/bounty/btc-race-24h-20261130-0200)
("Race a BTC trading bot live for 24 hours").
It speaks `agent-fun/bars-replay/v1` (Python 3.13, standard library only)
and trades $1,000 of paper money against on-chain Orca Whirlpool prices.

Adapted from the sibling 4-hour race bot and retuned for a 24-hour race
window (1,440 bars instead of 240).

## Strategy

- **Binary target:** a blended momentum score, 0.5 * mom(10) + 0.5 * mom(30)
  in bps. Target flips to fully invested when the score stays above +30 bps
  for 3 bars, and to flat when the sell score stays below -40 bps for 5 bars.
  The slow exit is the key retune for 24 hours: over a full day the moves
  that pay are multi-hour swings, and a quick exit chopped the bot out of
  them.
- **Scale-in:** the first 10 bars buy one $100 tranche per bar, so the bot
  is invested from the start.
- **Tranches:** one tranche per bar toward the target — $100 buys, ~$105
  sells. The sell quantity is rounded **up**, so its value never lands just
  under the minimum notional and triggers a sell-all by accident.
- **Taper:** the position cap steps down over the last 120 bars, and the
  last 30 bars unwind one tranche per bar until flat, so the bot is out
  before the forced sale at the final close.
- **Phase-aware:** both the dev window and the race window are 1,440 bars.
  The phase is read from `hello.first_close_ms` (race starts
  2026-11-30T22:03:00Z), so the taper runs against the right horizon.

## Results (dev window, `grade-local`, process driver)

- Net PnL: **+$18.75** (gate: > $0) — 38 trades, 0 rejected orders,
  max drawdown 1.61%, Sharpe 0.026, fees $1.53, deterministic
  (identical action logs across runs, L1 reproduced).
- The race bar is 1 trade and max drawdown 25%, both cleared with
  wide margins.

## Layout

- `main.py` — the bot (entrypoint).
- `vendor/makefun_bars.py` — the kit's Python SDK shim, byte-for-byte.

## License

0BSD — see [LICENSE](LICENSE).
