# Run report draft - DO NOT SUBMIT AS-IS

This draft mirrors the upstream `run-report.yml` issue template
(https://github.com/BYTEX-TRADE/bytex/blob/main/.github/ISSUE_TEMPLATE/run-report.yml).
Every bracketed field must be replaced with real output from actually
running the engine on your own machine. Do not invent numbers.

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

[YOUR WORDS after running. One documentation issue already spotted
while preparing this draft, to confirm or drop: in
`examples/community/README.md` the links to `../../docs/documents.md`
and `../documents/backtest-document.json` returned 404 on 2026-12-16;
the documents guide actually lives at `docs/concepts/documents.md`.]

## Did you use an AI assistant?

Yes. An AI assistant (Muse) helped research the hackathon rules, draft
the strategy document, the independent Python backtest and this report
template. The engine commands above still have to be run and verified
by me personally, and any output pasted here is from my own run.

## Discord username

[YOUR DISCORD USERNAME - required so prizes can be matched to you]
