"""A tiny eval harness for a coding agent (claude -p). Standard library only.

  python3 harness.py tasks/* --model haiku --n 5 --label haiku
  python3 harness.py tasks/* --model sonnet --n 5 --label sonnet-terse --prompt prompt-terse.md

A task folder holds prompt.md (plus optional prompt variants), starter/ (copied into the agent's work dir) and
hidden/ (unittest files named hidden_*.py, copied in only after the agent exits).
Each run is saved as results/<label>/<task>-<i>.json; existing runs are skipped,
so a crashed batch resumes where it stopped. Then results/RESULTS.md is rebuilt.
"""
import argparse, json, math, os, re, shutil, signal, subprocess, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RESULTS = Path(__file__).resolve().parent / "results"
AGENT_TIMEOUT, TEST_TIMEOUT = 600, 60


def agent_cmd(model, budget):
    return ["claude", "-p", "--model", model, "--output-format", "json",
            "--restricted", "--safe-mode", "--no-session-persistence",
            "--strict-mcp-config", "--mcp-config", '{"mcpServers":{}}',
            "--tools", "Bash,Read,Edit,Write,Glob,Grep", "--allowedTools", "Bash(python3 *)",
            "--permission-mode", "acceptEdits", "--permission-prompts", "none",
            "--max-budget-usd", str(budget)]


def run(cmd, cwd, timeout, stdin=""):
    """Run cmd in its own process group, so a timeout kills the agent and its children."""
    p = subprocess.Popen(cmd, cwd=cwd, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                         stderr=subprocess.PIPE, text=True, start_new_session=True)
    try:
        out, err = p.communicate(stdin, timeout=timeout)
        return p.returncode, out, err
    except subprocess.TimeoutExpired:
        os.killpg(p.pid, signal.SIGKILL)
        p.communicate()
        return None, "", "timeout"


def hidden_tests(task, work):
    """Copy the hidden tests in (overwriting any same-named file) and run only them."""
    for f in (task / "hidden").glob("hidden_*.py"):
        shutil.copy(f, work / f.name)
    # -I: the work dir can't shadow stdlib modules like unittest.
    code, out, err = run(["python3", "-I", "-m", "unittest", "discover", "-s", ".", "-p", "hidden_*.py"],
                         work, TEST_TIMEOUT)
    total = sum(f.read_text().count("def test_") for f in (task / "hidden").glob("hidden_*.py"))
    ran = re.search(r"Ran (\d+) test", err)
    bad = sum(int(n) for n in re.findall(r"(?:failures|errors)=(\d+)", err))
    ok = max(0, int(ran.group(1)) - bad) if ran and code is not None else 0  # import error: Ran 1, errors=1
    return {"tests_total": total, "tests_passed": min(ok, total),
            "passed": code == 0 and ok == total > 0, "test_log": err[-1500:]}


def trial(task, args, i):
    path = RESULTS / args.label / f"{task.name}-{i}.json"
    if path.exists():
        return json.loads(path.read_text())
    prompt = (task / args.prompt).read_text()
    rec = {"label": args.label, "model": args.model, "prompt": args.prompt, "task": task.name, "run": i}
    with tempfile.TemporaryDirectory(prefix="eval-") as tmp:
        work = Path(tmp) / "work"
        shutil.copytree(task / "starter", work)
        start = time.time()
        code, out, err = run(agent_cmd(args.model, args.budget), work, AGENT_TIMEOUT, prompt)
        rec["seconds"] = round(time.time() - start, 1)
        try:
            resp = json.loads(out)
        except ValueError:
            resp = {}
        rec["agent"] = ("timeout" if code is None else
                        "error" if code or resp.get("is_error") else "ok")
        rec["cost_usd"] = resp.get("total_cost_usd", 0.0)  # unknown on timeout: counted as 0
        rec["turns"] = resp.get("num_turns")
        rec["models"] = list(resp.get("modelUsage", {}))
        rec["denied"] = [str(d.get("tool_input", ""))[:200] for d in resp.get("permission_denials", [])]
        rec["reply"] = (resp.get("result") or err)[-1500:]
        rec["leak"] = any((work / f.name).exists() for f in (task / "hidden").glob("hidden_*.py"))
        rec.update(hidden_tests(task, work))  # scored even after a timeout: outcome counts
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(rec, indent=2))
    print(f"{args.label} {task.name} #{i}: {'PASS' if rec['passed'] else 'fail'} "
          f"{rec['tests_passed']}/{rec['tests_total']} ({rec['agent']}, ${rec['cost_usd']:.3f}, {rec['seconds']}s)")
    return rec


def wilson(k, n, z=1.96):
    """95% confidence interval for a pass rate of k out of n."""
    if n == 0:
        return 0.0, 0.0
    p, d = k / n, 1 + z * z / n
    mid, half = (p + z * z / (2 * n)) / d, z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, mid - half), min(1.0, mid + half)


def summarize(recs):
    n, k = len(recs), sum(r["passed"] for r in recs)
    cost = sum(r["cost_usd"] for r in recs)
    lo, hi = wilson(k, n)
    return {"runs": n, "passed": k, "pass_rate": k / n, "ci95": [round(lo, 2), round(hi, 2)],
            "tests_passed": sum(r["tests_passed"] for r in recs) / max(1, sum(r["tests_total"] for r in recs)),
            "failed_runs": sum(r["agent"] != "ok" for r in recs), "cost_usd": round(cost, 4),
            "cost_per_pass": round(cost / k, 4) if k else None,
            "mean_seconds": round(sum(r["seconds"] for r in recs) / n, 1),
            "leaks": sum(r["leak"] for r in recs)}


def report():
    recs = [json.loads(p.read_text()) for p in sorted(RESULTS.glob("*/*.json"))]
    groups = {}
    for r in recs:
        groups.setdefault((r["label"], r["task"]), []).append(r)
        groups.setdefault((r["label"], "ALL"), []).append(r)
    rows = {f"{label} / {task}": summarize(rs) for (label, task), rs in sorted(groups.items())}
    (RESULTS / "summary.json").write_text(json.dumps(rows, indent=2))
    lines = ["| label / task | pass | 95% CI | hidden tests | agent errors | cost | $ per pass | mean time |",
             "|---|---|---|---|---|---|---|---|"]
    for name, s in rows.items():
        cpp = f"${s['cost_per_pass']:.3f}" if s["cost_per_pass"] else "-"
        lines.append(f"| {name} | {s['passed']}/{s['runs']} | {s['ci95'][0]:.0%}-{s['ci95'][1]:.0%} | "
                     f"{s['tests_passed']:.0%} | {s['failed_runs']} | ${s['cost_usd']:.3f} | {cpp} | {s['mean_seconds']}s |")
    lines.append("\nConfidence: if two 95% intervals overlap, this sample can't tell the configs apart. Run more.")
    (RESULTS / "RESULTS.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("tasks", nargs="*", type=Path)
    ap.add_argument("--model", default="haiku")
    ap.add_argument("--label")
    ap.add_argument("--n", type=int, default=5)
    ap.add_argument("--prompt", default="prompt.md", help="prompt file inside each task folder")
    ap.add_argument("--budget", type=float, default=1.0, help="max USD per run")
    ap.add_argument("--jobs", type=int, default=2)
    args = ap.parse_args()
    args.label = args.label or args.model
    jobs = [(t, args, i) for t in args.tasks for i in range(1, args.n + 1)]
    with ThreadPoolExecutor(args.jobs) as pool:
        list(pool.map(lambda j: trial(*j), jobs))
    report()
