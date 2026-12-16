# Bytex Hackathon Prep (ammnesia22)

Staging repository for the
[Bytex Open-Source Trading Engine Hackathon](https://dorahacks.io/hackathon/bytex-trading-engine/detail)
on DoraHacks. This repo by itself is **not** a submission: the rules
require the work to land in the upstream engine repository
([BYTEX-TRADE/bytex](https://github.com/BYTEX-TRADE/bytex)) as an issue
or pull request, and the DoraHacks BUIDL links to that.

Deadline shown on DoraHacks: **2027/01/07 06:59 (UTC+7)**, i.e.
2027-01-06 23:59 UTC. Prizes are paid in USDT after judging.

## Prize tracks (from the hackathon page)

| Track | Prize | Slots |
| --- | ---: | ---: |
| Run report | $5 | 40 |
| Community strategy | $50 | 15 |
| Indicator | $50 | 4 |
| Sandbox adapter | $20 | 6 |
| Trading volume | $230 pool | - |

Total pool $1,500. One BUIDL can enter several tracks; prizes are
awarded in acceptance order, so earlier accepted work fills slots first.

## What is prepared here

- `strategy/trend-pullback-resumption.json` - original long-only 4h
  strategy document (EMA100 trend filter, RSI14 reclaim of 50,
  3.0 x ATR14 trailing stop, 0.5% risk per trade). The same document
  is staged on the fork branch
  [`community/trend-pullback-resumption`](https://github.com/ammnesia22/bytex/tree/community/trend-pullback-resumption/examples/community/ammnesia22-trend-pullback-resumption)
  under `examples/community/ammnesia22-trend-pullback-resumption/`
  with `README.md`, `strategy.json`, `backtest.json` and the unedited
  engine `result.json`, ready to open as an upstream PR.
- Engine backtest on public Binance BTCUSDT 4h bars
  (2023-11-01 to 2026-12-15 UTC, 6,841 bars, 10,000 USDT start):
  ending balance 12558.27 USDT (+25.58%), 75 trades, win rate 34.67%,
  profit factor 2.143, max drawdown 5.36%, Sharpe 1.109.
  The document also passes `documents validate` in the engine.
- `backtest/` - independent Python sanity backtest on the same public
  data plus a disclosed parameter sweep: +7.66% vs +4.67% buy and
  hold, 86 trades, profit factor 1.442, max drawdown 6.41%
  (see `backtest/RESULTS.md`). Sizing and fill details differ from
  the engine, so the numbers are not expected to match.
- `indicator/williams_r.py` + `tests/` - Williams %R prototype with
  hand-computed tests. Staging only: the indicator track needs a C#
  implementation upstream claimed on its indicator issue first, and
  Williams %R was already claimed by other participants, so this is
  not counted as an indicator-track entry.
- `run-report/DRAFT.md` - run report draft mirroring the upstream
  issue template, with placeholders for real local output.
- `submission/BUIDL_DRAFT.md` - DoraHacks BUIDL draft (title, tracks,
  description) with placeholders for the upstream links and Discord
  username.
- `.github/workflows/` - CI that runs the indicator tests, the
  public-data backtest and sweep, and validates plus backtests the
  strategy document in the Bytex engine from the fork branch.

## Checklist: requirements vs. prepared work

- [x] Read the hackathon rules and track requirements
- [x] Starred BYTEX-TRADE/bytex from the ammnesia22 account
- [x] Forked BYTEX-TRADE/bytex to ammnesia22/bytex
- [x] Original community strategy document + README on a fork branch
- [x] Validated the document in the Bytex engine
- [x] Backtested in the engine on public data and added the unedited
      `result.json` to the fork folder
- [x] Independent backtest on public data with fees/slippage, disclosed
- [x] Indicator prototype with tests (staging only, see above)
- [x] Apache-2.0 license, matching the upstream repository
- [ ] Clone the fork locally, build, run `backtest-ema-cross` and the
      live venue checks, and paste the real output into the run report
- [ ] Open the upstream PR and run-report issue (needs owner approval)
- [ ] Create the DoraHacks BUIDL with the PR/issue links and Discord
      username (needs owner approval; not submitted yet)

## AI disclosure

An AI assistant (Muse) helped research the rules and draft the
strategy, backtest, indicator prototype and report texts. Engine
commands and final outputs must be run and verified by the account
owner before submission.

## License

Apache-2.0, matching the upstream repository. See `LICENSE`.
