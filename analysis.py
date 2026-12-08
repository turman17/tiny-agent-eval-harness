"""Build RESULTS.md from the raw run files in results/ (and results-calibration/)."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
runs = [json.loads(p.read_text()) for p in sorted(HERE.glob("results/*/*.json"))]
calib = [json.loads(p.read_text()) for p in sorted(HERE.glob("results-calibration/*/*.json"))]
out = ["# Results", "",
       "Built by `analysis.py` from `results/*/*.json`. The main table is `results/RESULTS.md`, written by `harness.py`.", "",
       (HERE / "results" / "RESULTS.md").read_text(), "## Per-run cost and time", "",
       "| label | runs | models seen | cost min | cost max | time min | time max | agent errors | leaks |",
       "|---|---|---|---|---|---|---|---|---|"]
for label in sorted({r["label"] for r in runs}):
    rs = [r for r in runs if r["label"] == label]
    models = sorted({m for r in rs for m in r["models"]})
    c, t = [r["cost_usd"] for r in rs], [r["seconds"] for r in rs]
    out.append(f"| {label} | {len(rs)} | {', '.join(models)} | ${min(c):.4f} | ${max(c):.4f} | "
               f"{min(t)}s | {max(t)}s | {sum(r['agent'] != 'ok' for r in rs)} | {sum(r['leak'] for r in rs)} |")

out += ["", "## render-table with the terse prompt: did the agent read SPEC.md?", "",
        "`read SPEC.md` = the agent's final reply mentions `SPEC.md` (a proxy: the harness doesn't save transcripts).", "",
        "| label | run | read SPEC.md | hidden tests passed | turns | cost |", "|---|---|---|---|---|---|"]
for r in runs:
    if r["task"] == "render-table" and r["prompt"] == "prompt-terse.md":
        out.append(f"| {r['label']} | {r['run']} | {'yes' if 'SPEC.md' in r['reply'] else 'no'} | "
                   f"{r['tests_passed']}/{r['tests_total']} | {r['turns']} | ${r['cost_usd']:.4f} |")

total = sum(r["cost_usd"] for r in runs + calib)
out += ["", "## Totals", "",
        f"- Recorded runs: {len(runs)} in `results/` + {len(calib)} calibration runs in `results-calibration/` = {len(runs) + len(calib)}.",
        f"- Recorded cost: ${total:.4f}.",
        "- Not recorded: about 7 smoke and isolation-check calls made while building the harness (all haiku; their files were deleted).", ""]
(HERE / "RESULTS.md").write_text("\n".join(out))
print("\n".join(out))
