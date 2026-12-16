"""Small, disclosed parameter sweep for the strategy document.

The first parameter set (EMA50, RSI reclaim 45, 2.5x ATR trailing) was
backtested as-is and lost money after fees. This sweep checks a small
grid of slower / stricter variants on the same data and rules so the
document's parameters can be chosen for robustness (fewer whipsaws,
controlled drawdown) instead of cherry-picking a single lucky cell.
In-sample selection can overfit; the chosen set still needs Bytex
engine validation and out-of-sample checking before any live use.
"""

from backtest import (
    FEE_RATE,
    MAX_POSITION_PERCENT,
    RISK_PERCENT,
    SLIPPAGE,
    STARTING_BALANCE,
    TRADE_START,
    atr_series,
    ema_series,
    fetch_klines,
    rsi_series,
    to_ms,
)


def simulate(bars, ema, rsi, atr, rsi_level, atr_multiple):
    cash = STARTING_BALANCE
    qty = 0.0
    entry_price = 0.0
    entry_fee = 0.0
    entry_time = None
    peak_close = 0.0
    pending_atr = None
    pending_exit = False
    trades = 0
    wins = 0
    equity_curve = []
    start_ms = to_ms(TRADE_START)

    def close(price):
        nonlocal cash, qty, trades, wins
        proceeds = qty * price
        fee = proceeds * FEE_RATE
        pnl = proceeds - fee - (qty * entry_price + entry_fee)
        cash += proceeds - fee
        trades += 1
        wins += 1 if pnl > 0 else 0
        qty = 0.0

    for i, bar in enumerate(bars):
        if bar["t"] < start_ms:
            continue
        if pending_atr is not None and qty == 0:
            price = bar["o"] * (1 + SLIPPAGE)
            qty = min(
                cash * RISK_PERCENT / 100.0 / (atr_multiple * pending_atr),
                cash * MAX_POSITION_PERCENT / 100.0 / price,
            )
            entry_price = price
            entry_fee = qty * price * FEE_RATE
            entry_time = bar["t"]
            peak_close = price
            cash -= qty * price + entry_fee
            pending_atr = None
        if pending_exit and qty > 0:
            close(bar["o"] * (1 - SLIPPAGE))
            pending_exit = False
        if qty > 0 and entry_time is not None and entry_time < bar["t"] and atr[i - 1]:
            stop = peak_close - atr_multiple * atr[i - 1]
            if bar["l"] <= stop:
                close(min(bar["o"], stop) * (1 - SLIPPAGE))
        if qty > 0:
            peak_close = max(peak_close, bar["c"])
            if ema[i] is not None and bar["c"] < ema[i]:
                pending_exit = True
        elif (
            ema[i] is not None
            and rsi[i] is not None
            and rsi[i - 1] is not None
            and atr[i]
            and bar["c"] > ema[i]
            and rsi[i - 1] <= rsi_level < rsi[i]
        ):
            pending_atr = atr[i]
        equity_curve.append(cash + (qty * bar["c"] * (1 - FEE_RATE - SLIPPAGE) if qty else 0.0))

    if qty > 0:
        close(bars[-1]["c"] * (1 - SLIPPAGE))
        equity_curve[-1] = cash
    peak = equity_curve[0]
    max_dd = 0.0
    for value in equity_curve:
        peak = max(peak, value)
        max_dd = max(max_dd, (peak - value) / peak)
    return {
        "return_percent": (cash / STARTING_BALANCE - 1) * 100,
        "trades": trades,
        "win_rate": wins / trades * 100 if trades else 0.0,
        "max_dd": max_dd * 100,
    }


def main():
    bars = fetch_klines()
    closes = [b["c"] for b in bars]
    rsi = rsi_series(closes, 14)
    atr = atr_series(bars, 14)
    print("# Parameter sweep (same data and rules as backtest.py)")
    print()
    print("| EMA | RSI reclaim | ATR multiple | Return % | Trades | Win % | Max DD % |")
    print("| ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
    for ema_period in (50, 100, 150):
        ema = ema_series(closes, ema_period)
        for rsi_level in (45, 50, 55):
            for atr_multiple in (2.5, 3.0, 3.5):
                r = simulate(bars, ema, rsi, atr, rsi_level, atr_multiple)
                print(
                    "| %d | %d | %.1f | %.2f | %d | %.1f | %.2f |"
                    % (ema_period, rsi_level, atr_multiple, r["return_percent"], r["trades"], r["win_rate"], r["max_dd"])
                )


if __name__ == "__main__":
    main()
