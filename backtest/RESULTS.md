# Backtest results (independent Python sanity check)

Run: https://github.com/ammnesia22/bytex-hackathon-prep/actions/runs/49793559504
(full trade list and `results.json` are in that run's artifact and job summary)

This is not a Bytex engine result. It mirrors
`strategy/trend-pullback-resumption.json` in plain Python on public
Binance BTCUSDT 4h klines from `data-api.binance.vision`
(warm-up from 2023-11-01, trading 2024-01-01 to 2026-12-15 UTC).
Signals are evaluated on a bar close and filled at the next bar open.
Fees 0.10% and slippage 0.05% per side. Risk 0.5% of equity per trade,
position capped at 25% of equity, 3.0 x ATR14 trailing stop.

| Metric | Value |
| --- | --- |
| Bars fetched / traded | 6846 / 6480 |
| Starting balance | 10000.00 USDT |
| Final equity | 10766.42 USDT |
| Total return | 7.66% |
| Buy and hold return | 4.67% |
| Trades | 86 |
| Win rate | 30.23% |
| Profit factor | 1.442 |
| Max drawdown | 6.41% |
| Sharpe (annualized) | 0.782 |
| Exposure | 28.29% of bars |

## Parameter selection (disclosed)

The first parameter set (EMA50, RSI reclaim 45, 2.5 x ATR) lost
0.92% after fees over the same period. A small sweep
(`sweep.py`, same data and rules) showed a broad, stable region
around EMA100-150, RSI reclaim 45-50 and ATR multiple 3.0-3.5
(returns roughly +5.8% to +7.9%, max drawdown roughly 4.2% to 6.6%).
The document uses the middle of that region: EMA100, RSI reclaim 50,
3.0 x ATR. In-sample selection can overfit, so treat this as a
sanity check, not proof of edge.
