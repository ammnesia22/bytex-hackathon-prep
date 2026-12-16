# Trend Pullback Resumption

Author: [@ammnesia22](https://github.com/ammnesia22)

A long-only 4h strategy document for the Bytex community examples.
It waits for a pullback inside an existing uptrend to resume instead of
buying the first dip or chasing a fresh breakout.

## Rules

- **Trend filter:** close above EMA100.
- **Setup:** while above EMA100, RSI14 dipping below 50 arms the setup;
  a close below EMA100 before entry disarms it.
- **Entry:** RSI14 crosses back up through 50 while the trend filter
  holds (momentum reclaiming after a pullback), filled at market.
- **Exit:** close below EMA100 (trend break), or a 3.0 x ATR14 trailing
  stop behind the close, with the initial stop 3.0 x ATR14 below entry.
- **Sizing:** risk 0.5% of equity per trade against the EMA100 level,
  position capped at 25% of equity, no leverage, no shorting.
- **Instrument in the document:** BTCUSDT on Binance, 4h bars.

## Why this shape

The bundled examples cover a plain EMA cross, RSI mean reversion and a
support bounce. This document combines a trend filter with a momentum
reclaim so entries only happen when both direction and timing agree,
and it sizes from ATR so the same document behaves consistently when
volatility changes.

## Backtest

An independent Python sanity backtest on public Binance BTCUSDT 4h data
(2024-01-01 to 2026-12-15, 0.10% fees and 0.05% slippage per side,
signals on bar close filled at next bar open) lives in
[`../backtest/`](../backtest/) of the staging repository, together with
a disclosed parameter sweep: +7.66% vs +4.67% buy and hold, 86 trades,
profit factor 1.442, max drawdown 6.41%. That is not a Bytex engine
result. Validating this document and backtesting it in Bytex itself is
still required before the upstream PR, and the unedited engine
`result.json` must be included in the community folder:

```bash
dotnet run --project src/Bytex.Cli -- documents validate --document examples/community/ammnesia22-trend-pullback-resumption/strategy.json
```

## Files

- `trend-pullback-resumption.json` - the strategy document.
- Upstream target: `examples/community/ammnesia22-trend-pullback-resumption/`
  with `README.md`, `strategy.json`, `backtest.json` and the engine
  `result.json`.

## Risk note

Example strategy for education and engine testing, not financial
advice. Past backtest results do not predict future returns.
