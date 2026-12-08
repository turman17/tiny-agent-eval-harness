# Results

Built by `analysis.py` from `results/*/*.json`. The main table is `results/RESULTS.md`, written by `harness.py`.

| label / task | pass | 95% CI | hidden tests | agent errors | cost | $ per pass | mean time |
|---|---|---|---|---|---|---|---|
| easy-haiku / ALL | 15/15 | 80%-100% | 100% | 0 | $0.038 | $0.003 | 15.8s |
| easy-haiku / fix-merge-intervals | 5/5 | 57%-100% | 100% | 0 | $0.012 | $0.002 | 14.3s |
| easy-haiku / invoice-total | 5/5 | 57%-100% | 100% | 0 | $0.013 | $0.003 | 15.9s |
| easy-haiku / parse-duration | 5/5 | 57%-100% | 100% | 0 | $0.013 | $0.003 | 17.2s |
| haiku-full / ALL | 15/15 | 80%-100% | 100% | 0 | $0.072 | $0.005 | 28.8s |
| haiku-full / fix-ttl-cache | 5/5 | 57%-100% | 100% | 0 | $0.022 | $0.004 | 24.3s |
| haiku-full / render-table | 5/5 | 57%-100% | 100% | 0 | $0.026 | $0.005 | 33.8s |
| haiku-full / speed-up-dedupe | 5/5 | 57%-100% | 100% | 0 | $0.024 | $0.005 | 28.3s |
| haiku-terse / ALL | 13/15 | 62%-96% | 84% | 0 | $0.057 | $0.004 | 23.9s |
| haiku-terse / fix-ttl-cache | 5/5 | 57%-100% | 100% | 0 | $0.017 | $0.003 | 20.7s |
| haiku-terse / render-table | 3/5 | 23%-88% | 67% | 0 | $0.025 | $0.008 | 30.3s |
| haiku-terse / speed-up-dedupe | 5/5 | 57%-100% | 100% | 0 | $0.015 | $0.003 | 20.8s |
| sonnet-terse / ALL | 12/15 | 55%-93% | 77% | 0 | $0.444 | $0.037 | 15.0s |
| sonnet-terse / fix-ttl-cache | 5/5 | 57%-100% | 100% | 0 | $0.126 | $0.025 | 13.0s |
| sonnet-terse / render-table | 2/5 | 12%-77% | 52% | 0 | $0.166 | $0.083 | 17.3s |
| sonnet-terse / speed-up-dedupe | 5/5 | 57%-100% | 100% | 0 | $0.152 | $0.030 | 14.6s |

Confidence: if two 95% intervals overlap, this sample can't tell the configs apart. Run more.

## Per-run cost and time

| label | runs | models seen | cost min | cost max | time min | time max | agent errors | leaks |
|---|---|---|---|---|---|---|---|---|
| easy-haiku | 15 | claude-haiku-5-5 | $0.0018 | $0.0032 | 11.5s | 18.3s | 0 | 0 |
| haiku-full | 15 | claude-haiku-5-5 | $0.0029 | $0.0066 | 19.2s | 45.1s | 0 | 0 |
| haiku-terse | 15 | claude-haiku-5-5 | $0.0020 | $0.0077 | 14.2s | 47.2s | 0 | 0 |
| sonnet-terse | 15 | claude-sonnet-5-5 | $0.0220 | $0.0430 | 11.9s | 22.1s | 0 | 0 |

## render-table with the terse prompt: did the agent read SPEC.md?

`read SPEC.md` = the agent's final reply mentions `SPEC.md` (a proxy: the harness doesn't save transcripts).

| label | run | read SPEC.md | hidden tests passed | turns | cost |
|---|---|---|---|---|---|
| haiku-terse | 1 | yes | 18/18 | 8 | $0.0066 |
| haiku-terse | 2 | no | 3/18 | 6 | $0.0027 |
| haiku-terse | 3 | yes | 18/18 | 8 | $0.0077 |
| haiku-terse | 4 | yes | 18/18 | 9 | $0.0057 |
| haiku-terse | 5 | no | 3/18 | 5 | $0.0020 |
| sonnet-terse | 1 | yes | 18/18 | 5 | $0.0430 |
| sonnet-terse | 2 | no | 4/18 | 6 | $0.0297 |
| sonnet-terse | 3 | no | 3/18 | 6 | $0.0289 |
| sonnet-terse | 4 | yes | 18/18 | 5 | $0.0370 |
| sonnet-terse | 5 | no | 4/18 | 6 | $0.0278 |

## Totals

- Recorded runs: 60 in `results/` + 2 calibration runs in `results-calibration/` = 62.
- Recorded cost: $0.6225.
- Not recorded: about 7 smoke and isolation-check calls made while building the harness (all haiku; their files were deleted).
