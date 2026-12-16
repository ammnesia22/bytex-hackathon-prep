# Run report draft - DO NOT SUBMIT AS-IS

This draft mirrors the upstream `run-report.yml` issue template
(https://github.com/BYTEX-TRADE/bytex/blob/main/.github/ISSUE_TEMPLATE/run-report.yml).
Every bracketed field must be replaced with real output from actually
running the engine on your own machine. Do not invent numbers.
CI output is not a substitute for your own local run.

## Checklist (template requires all)

- [ ] I forked the repository and starred it
- [ ] I cloned my fork and ran the commands below myself
- [ ] This is my first run report (one per person)
- [ ] I read the README before running anything

## Commands to run

```bash
git clone https://github.com/ammnesia22/bytex.git
cd bytex
dotnet --version
dotnet build Bytex.slnx
dotnet run --project examples/Bytex.Examples -- backtest-ema-cross
dotnet test tests/Bytex.Exchanges.Tests --filter "Category=Live" --logger "console;verbosity=detailed"
```

Note: the live check needs internet and uses public endpoints only -
no API keys. If your network blocks an exchange, paste the exact error
instead of a summary.

## Operating system

[PASTE: e.g. Windows 11 23H2 / Ubuntu 24.04 / macOS 15 - from your machine]

## .NET SDK version

[PASTE exact output of `dotnet --version`]

## Build result

[PASTE the last lines of `dotnet build Bytex.slnx`, including warning count]

## backtest-ema-cross output

[PASTE the full summary block: trades, final equity, return, drawdown]

## Live venue check

- Passed: [n]
- Failed: [n]
- Skipped: [n]
- Venues that failed and the exact error for each: [PASTE]

## What worked

[YOUR WORDS after running: what was smooth, what matched the README]

## What broke or confused you

[YOUR WORDS after running. Only report problems you actually hit.
Note: the links in `examples/community/README.md` to
`../../docs/concepts/documents.md` and
`../configs/backtest-document.json` were re-checked on 2026-12-16 and
resolve correctly, so do not report them as broken.]

## Did you use an AI assistant?

Yes. An AI assistant (Muse) helped research the hackathon rules and
draft the strategy document, backtest code and this report text. The
commands above and every output pasted here were run by me on my own
machine.

## Discord username

[FILL IN - must match the Discord account used for prize matching]
