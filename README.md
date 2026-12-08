# tiny-agent-eval-harness

A ~140-line, stdlib-only Python harness that evaluates a coding agent (`claude -p`) the way you'd evaluate an ML model: a held-out test set the agent never sees, several runs per task, pass rate with a confidence interval, and cost per passed task.

## Layout

```
harness.py          the harness (one file, standard library only)
selfcheck.py        tests the tests: hidden tests must FAIL on starter/ and PASS on reference/
analysis.py         builds RESULTS.md (extra breakdowns) from the raw run files
charts.py           draws the article's SVG charts from the raw results
tasks/              the 3 tasks used for the comparison
  <task>/prompt.md        full prompt (points at the spec)
  <task>/prompt-terse.md  terse prompt (the kind of thing people really type)
  <task>/starter/         copied into a fresh temp dir; the agent works there
  <task>/hidden/          hidden_*.py unittest files, copied in only AFTER the agent exits
  <task>/reference/       a known-good solution, used only by selfcheck.py
tasks-round1/       3 easier tasks from the first round (all saturated, see RESULTS.md)
results/<label>/    one JSON file per run (raw results)
results/summary.json, results/RESULTS.md   built from the run files by harness.py
results-calibration/   2 render-table runs made before its starter table.py lost a "See SPEC.md" docstring (excluded)
run-log.txt         console output of the main batch
```

## What it found (details in RESULTS.md)

- Round 1 (3 easy tasks) and round 2 with a full prompt: haiku passed 15/15 both times (ceiling effect).
- Terse prompts: haiku 13/15, sonnet 12/15. All failures are on `render-table`, where the terse prompt doesn't mention `SPEC.md`: every run whose reply mentions SPEC.md passed 18/18 hidden tests, every other run 3-4/18 (5 of 10 runs found it).
- Cost per passed task: haiku-full $0.0048, haiku-terse $0.0044, sonnet-terse $0.0370. With n=5 per task the 95% intervals overlap, so pass rates can't rank the configs.
- 62 recorded runs, $0.62 total.

## Rerun

Needs Python 3.10+ and Claude Code (`claude`) logged in. No pip installs.

```bash
python3 selfcheck.py                                   # no API calls
python3 harness.py tasks/* --model haiku --n 5 --label haiku-full
python3 harness.py tasks/* --model haiku --n 5 --label haiku-terse --prompt prompt-terse.md
python3 harness.py tasks/* --model sonnet --n 5 --label sonnet-terse --prompt prompt-terse.md
python3 harness.py tasks-round1/* --model haiku --n 5 --label easy-haiku
```

Existing run files are skipped, so delete `results/<label>/` to rerun a config. Running `python3 harness.py` with no tasks just rebuilds `RESULTS.md`.

## Isolation, and what still applies

Each run: `claude -p --output-format json --restricted --safe-mode --no-session-persistence --strict-mcp-config --mcp-config '{"mcpServers":{}}' --tools Bash,Read,Edit,Write,Glob,Grep --allowedTools "Bash(python3 *)" --permission-mode acceptEdits --permission-prompts none --max-budget-usd 1`, in a fresh `tempfile` dir that contains only `starter/`.

- `--restricted` ignores user/project/local settings files and confines the file tools to the work dir. `--safe-mode` turns off CLAUDE.md, skills, plugins and hooks. Managed (policy) settings and the default Claude Code system prompt still apply.
- Bash is allowed only for `python3 ...` commands. That is not a sandbox: `python3 -c` could read any file the user can. The hidden tests live in this repo, whose path is never given to the agent, and `leak` in every run file checks that no `hidden_*.py` existed in the work dir before the harness copied them in.
- Hidden tests run with `python3 -I`, so files the agent leaves behind can't shadow `unittest`.
- The agent gets 600 s, the tests 60 s; on timeout the whole process group is killed. A timed-out or errored run still counts in the denominator and is scored on whatever it left on disk. Cost of a timed-out run is unknown and recorded as 0.

Run on 2026-12-08 with Claude Code 2.1.302 (`haiku` = claude-haiku-5-5, `sonnet` = claude-sonnet-5-5).
