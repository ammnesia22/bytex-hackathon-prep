# BUIDL draft - do not submit until the links below are real

Hackathon: https://dorahacks.io/hackathon/bytex-trading-engine/detail
Deadline shown on DoraHacks: 2027/01/07 06:59 (UTC+7), i.e. 2027-01-06 23:59 UTC.
Prizes are paid in USDT after judging; the submission itself must link
to work in the upstream engine repository
(https://github.com/BYTEX-TRADE/bytex) - a personal staging repo alone
does not count.

## Title

Trend Pullback Resumption strategy + run report (ammnesia22)

## Tracks to select

- Community Strategy
- Run Report

(Only select a track whose upstream link below is finished. The
Williams %R prototype in this staging repo is not an indicator-track
submission: that track needs a C# implementation in the upstream repo
claimed on its indicator issue first, and Williams %R was already
claimed by other participants.)

## Description (paste as Markdown)

## Track: Community Strategy + Run Report

**GitHub username:** ammnesia22
**Discord username:** [FILL IN - must match the Discord account used for prize matching]

### Community strategy

- Pull request: [PASTE upstream PR URL - examples/community/ammnesia22-trend-pullback-resumption/]
- Long-only BTCUSDT 4h strategy document: enter when price is above
  EMA100 and RSI14 reclaims 50 after a pullback; exit on a close below
  EMA100 or a 3.0 x ATR14 trailing stop; risk 0.5% per trade, position
  capped at 25% of equity, no leverage, no shorting.
- Document validated with the engine (`documents validate` passes).
- Engine backtest on public Binance BTCUSDT 4h bars
  (2023-11-01 to 2026-12-15 UTC, 6,841 bars, 10,000 USDT start):
  ending balance 12558.27 USDT (+25.58%), 75 trades, win rate 34.67%,
  profit factor 2.143, max drawdown 5.36%, Sharpe 1.109.
  The unedited `result.json` is in the PR folder.
- Independent sanity backtest on public Binance BTCUSDT 4h data
  (2024-01-01 to 2026-12-15, 0.10% fees and 0.05% slippage per side),
  with a disclosed parameter sweep: +7.66% vs +4.67% buy and hold,
  86 trades, profit factor 1.442, max drawdown 6.41%.
  https://github.com/ammnesia22/bytex-hackathon-prep/tree/main/backtest

### Run report

- Issue: [PASTE upstream run-report issue URL]
- Forked and starred the repository, cloned my fork, built the
  solution, ran `backtest-ema-cross` and the live venue check myself.
  Details, OS, .NET version and full outputs are in the issue.

### AI disclosure

An AI assistant (Muse) helped research the rules and draft the
strategy document, backtest code and report text. All engine commands
and outputs reported here were run and verified by me.

## Before pressing Submit Build

- [ ] Upstream strategy PR is open (ideally merged) and linked above
- [ ] Upstream run-report issue is open and linked above
- [ ] Discord username filled in and joined the Bytex Discord
- [x] Starred and forked BYTEX-TRADE/bytex from the ammnesia22 account
- [x] Strategy document validated and backtested in the engine
