"""Independent sanity backtest for trend-pullback-resumption.json.

This is NOT a Bytex engine result. It mirrors the strategy document's
rules in plain Python on public Binance spot klines so the idea can be
checked before the document is validated and backtested in Bytex itself
(which is still a required step before any upstream PR).

Rules mirrored from the document:
  entry : close > ema_trend and RSI14 crosses up through 50
  exit  : close < ema_trend, or a 3.0 x ATR14 trailing stop
  sizing: risk 0.5% of equity per trade, position capped at 25% of equity
Signals are evaluated on a bar close and filled at the next bar open
(no lookahead). Fees are 0.10% per side and slippage is 0.05% per side.
The trailing stop uses the highest close since entry and the previous
bar's ATR, checked against the current bar's low. Bytex may apply its
trailing stop differently, so numbers will not match the engine exactly.

Data: BTCUSDT 4h klines from Binance's public market-data endpoint
(data-api.binance.vision), warm-up from 2023-11-01, trading from
2024-01-01 to 2026-12-15 UTC. No API key is needed or used.
"""

from __future__ import annotations

import json
import math
import os
import statistics
import urllib.parse
import urllib.request
from datetime import datetime, timezone

SYMBOL = "BTCUSDT"
INTERVAL = "4h"
WARMUP_START = "2023-11-01"
TRADE_START = "2024-01-01"
TRADE_END_EXCLUSIVE = "2026-12-16"
STARTING_BALANCE = 10_000.0
FEE_RATE = 0.001
SLIPPAGE = 0.0005
RISK_PERCENT = 0.5
MAX_POSITION_PERCENT = 25.0
ATR_MULTIPLE = 3.0


def to_ms(date: str) -> int:
    dt = datetime.strptime(date, "%Y-%m-%d").replace(tzinfo=timezone.utc)
    return int(dt.timestamp() * 1000)


def fetch_klines():
    bars = []
    start = to_ms(WARMUP_START)
    end = to_ms(TRADE_END_EXCLUSIVE)
    while start < end:
        params = urllib.parse.urlencode(
            {
                "symbol": SYMBOL,
                "interval": INTERVAL,
                "startTime": start,
                "endTime": end,
                "limit": 1000,
            }
        )
        url = "https://data-api.binance.vision/api/v3/klines?" + params
        request = urllib.request.Request(url, headers={"User-Agent": "bytex-hackathon-prep/1.0"})
        with urllib.request.urlopen(request, timeout=30) as response:
            rows = json.load(response)
        if not rows:
            break
        for row in rows:
            bars.append(
                {
                    "t": int(row[0]),
                    "o": float(row[1]),
                    "h": float(row[2]),
                    "l": float(row[3]),
                    "c": float(row[4]),
                }
            )
        start = int(rows[-1][0]) + 1
    bars = [b for b in bars if b["t"] < end]
    if len(bars) < 200:
        raise RuntimeError("unexpectedly few bars returned: %d" % len(bars))
    return bars


def ema_series(closes, period):
    out = [None] * len(closes)
    if len(closes) < period:
        return out
    value = sum(closes[:period]) / period
    out[period - 1] = value
    k = 2.0 / (period + 1)
    for i in range(period, len(closes)):
        value = closes[i] * k + value * (1 - k)
        out[i] = value
    return out


def rsi_series(closes, period=14):
    out = [None] * len(closes)
    if len(closes) <= period:
        return out
    gains = [max(closes[i] - closes[i - 1], 0.0) for i in range(1, period + 1)]
    losses = [max(closes[i - 1] - closes[i], 0.0) for i in range(1, period + 1)]
    avg_gain = sum(gains) / period
    avg_loss = sum(losses) / period
    for i in range(period, len(closes)):
        if i > period:
            change = closes[i] - closes[i - 1]
            avg_gain = (avg_gain * (period - 1) + max(change, 0.0)) / period
            avg_loss = (avg_loss * (period - 1) + max(-change, 0.0)) / period
        out[i] = 100.0 if avg_loss == 0 else 100.0 - 100.0 / (1.0 + avg_gain / avg_loss)
    return out


def atr_series(bars, period=14):
    out = [None] * len(bars)
    if len(bars) <= period:
        return out
    true_ranges = []
    for i in range(1, len(bars)):
        prev_close = bars[i - 1]["c"]
        true_ranges.append(
            max(
                bars[i]["h"] - bars[i]["l"],
                abs(bars[i]["h"] - prev_close),
                abs(bars[i]["l"] - prev_close),
            )
        )
    value = sum(true_ranges[:period]) / period
    out[period] = value
    for i in range(period + 1, len(bars)):
        value = (value * (period - 1) + true_ranges[i - 1]) / period
        out[i] = value
    return out


def iso(ms):
    return datetime.fromtimestamp(ms / 1000, tz=timezone.utc).strftime("%Y-%m-%d %H:%M UTC")


def run():
    bars = fetch_klines()
    closes = [b["c"] for b in bars]
    ema_trend = ema_series(closes, 100)
    rsi14 = rsi_series(closes, 14)
    atr14 = atr_series(bars, 14)
    trade_start_ms = to_ms(TRADE_START)

    cash = STARTING_BALANCE
    qty = 0.0
    entry_price = 0.0
    entry_fee = 0.0
    entry_time = None
    peak_close = 0.0
    pending_entry_atr = None
    pending_exit = False
    trades = []
    equity_curve = []
    exposure_bars = 0
    total_bars = 0
    first_trade_close = None

    def close_position(price, when, reason):
        nonlocal cash, qty
        proceeds = qty * price
        fee = proceeds * FEE_RATE
        pnl = proceeds - fee - (qty * entry_price + entry_fee)
        cash += proceeds - fee
        trades.append(
            {
                "entry_time": iso(entry_time),
                "exit_time": iso(when),
                "entry_price": round(entry_price, 2),
                "exit_price": round(price, 2),
                "quantity": round(qty, 6),
                "pnl_usdt": round(pnl, 2),
                "reason": reason,
            }
        )
        qty = 0.0

    for i, bar in enumerate(bars):
        if bar["t"] < trade_start_ms:
            continue
        total_bars += 1
        if first_trade_close is None:
            first_trade_close = bar["c"]

        if pending_entry_atr is not None and qty == 0:
            price = bar["o"] * (1 + SLIPPAGE)
            distance = ATR_MULTIPLE * pending_entry_atr
            qty = min(
                cash * RISK_PERCENT / 100.0 / distance,
                cash * MAX_POSITION_PERCENT / 100.0 / price,
            )
            entry_price = price
            entry_fee = qty * price * FEE_RATE
            entry_time = bar["t"]
            peak_close = price
            cash -= qty * price + entry_fee
            pending_entry_atr = None

        if pending_exit and qty > 0:
            close_position(bar["o"] * (1 - SLIPPAGE), bar["t"], "trend_break")
            pending_exit = False

        if qty > 0 and entry_time is not None and entry_time < bar["t"] and atr14[i - 1]:
            stop = peak_close - ATR_MULTIPLE * atr14[i - 1]
            if bar["l"] <= stop:
                close_position(min(bar["o"], stop) * (1 - SLIPPAGE), bar["t"], "trailing_stop")

        if qty > 0:
            exposure_bars += 1
            peak_close = max(peak_close, bar["c"])
            if ema_trend[i] is not None and bar["c"] < ema_trend[i]:
                pending_exit = True
        elif (
            ema_trend[i] is not None
            and rsi14[i] is not None
            and rsi14[i - 1] is not None
            and atr14[i]
            and bar["c"] > ema_trend[i]
            and rsi14[i - 1] <= 50 < rsi14[i]
        ):
            pending_entry_atr = atr14[i]

        equity = cash + (qty * bar["c"] * (1 - FEE_RATE - SLIPPAGE) if qty > 0 else 0.0)
        equity_curve.append(equity)

    if qty > 0:
        last = bars[-1]
        close_position(last["c"] * (1 - SLIPPAGE), last["t"], "end_of_period")
        equity_curve[-1] = cash

    final_equity = cash
    wins = [t for t in trades if t["pnl_usdt"] > 0]
    losses = [t for t in trades if t["pnl_usdt"] <= 0]
    gross_win = sum(t["pnl_usdt"] for t in wins)
    gross_loss = abs(sum(t["pnl_usdt"] for t in losses))
    peak = equity_curve[0]
    max_drawdown = 0.0
    for value in equity_curve:
        peak = max(peak, value)
        max_drawdown = max(max_drawdown, (peak - value) / peak)
    returns = [
        equity_curve[i] / equity_curve[i - 1] - 1
        for i in range(1, len(equity_curve))
        if equity_curve[i - 1] > 0
    ]
    sharpe = 0.0
    if len(returns) > 1 and statistics.pstdev(returns) > 0:
        sharpe = statistics.mean(returns) / statistics.pstdev(returns) * math.sqrt(6 * 365)

    result = {
        "strategy": "trend-pullback-resumption",
        "note": "Independent Python sanity backtest on public data; not a Bytex engine result.",
        "symbol": SYMBOL,
        "interval": INTERVAL,
        "data_source": "https://data-api.binance.vision/api/v3/klines",
        "warmup_from": WARMUP_START,
        "trading_from": TRADE_START,
        "trading_to": "2026-12-15",
        "bars_fetched": len(bars),
        "bars_traded": total_bars,
        "starting_balance_usdt": STARTING_BALANCE,
        "final_equity_usdt": round(final_equity, 2),
        "total_return_percent": round((final_equity / STARTING_BALANCE - 1) * 100, 2),
        "buy_and_hold_return_percent": round((closes[-1] / first_trade_close - 1) * 100, 2),
        "trades": len(trades),
        "win_rate_percent": round(len(wins) / len(trades) * 100, 2) if trades else 0.0,
        "profit_factor": round(gross_win / gross_loss, 3) if gross_loss else None,
        "max_drawdown_percent": round(max_drawdown * 100, 2),
        "sharpe_annualized": round(sharpe, 3),
        "exposure_percent": round(exposure_bars / total_bars * 100, 2) if total_bars else 0.0,
        "fee_rate_percent_per_side": FEE_RATE * 100,
        "slippage_percent_per_side": SLIPPAGE * 100,
        "trade_list": trades,
    }

    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "results.json"), "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=2)
        fh.write("\n")

    lines = [
        "# Backtest report: Trend Pullback Resumption",
        "",
        "Independent Python sanity backtest on public Binance data. "
        "This is not a Bytex engine result; validating and backtesting the "
        "document in Bytex itself is still required before any upstream PR.",
        "",
        "| Metric | Value |",
        "| --- | --- |",
        "| Symbol / timeframe | %s %s |" % (SYMBOL, INTERVAL),
        "| Trading period | %s to 2026-12-15 UTC (warm-up from %s) |" % (TRADE_START, WARMUP_START),
        "| Bars fetched / traded | %d / %d |" % (len(bars), total_bars),
        "| Starting balance | %.2f USDT |" % STARTING_BALANCE,
        "| Final equity | %.2f USDT |" % final_equity,
        "| Total return | %.2f%% |" % result["total_return_percent"],
        "| Buy and hold return | %.2f%% |" % result["buy_and_hold_return_percent"],
        "| Trades | %d |" % len(trades),
        "| Win rate | %.2f%% |" % result["win_rate_percent"],
        "| Profit factor | %s |" % result["profit_factor"],
        "| Max drawdown | %.2f%% |" % result["max_drawdown_percent"],
        "| Sharpe (annualized) | %.3f |" % sharpe,
        "| Exposure | %.2f%% of bars |" % result["exposure_percent"],
        "| Fees / slippage | 0.10%% / 0.05%% per side |",
        "",
        "## Trades",
        "",
        "| Entry | Exit | Entry price | Exit price | PnL (USDT) | Reason |",
        "| --- | --- | ---: | ---: | ---: | --- |",
    ]
    for t in trades:
        lines.append(
            "| %s | %s | %.2f | %.2f | %.2f | %s |"
            % (t["entry_time"], t["exit_time"], t["entry_price"], t["exit_price"], t["pnl_usdt"], t["reason"])
        )
    report = "\n".join(lines) + "\n"
    with open(os.path.join(here, "results.md"), "w", encoding="utf-8") as fh:
        fh.write(report)
    print(report)


if __name__ == "__main__":
    run()
