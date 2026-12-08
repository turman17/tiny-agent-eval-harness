"""Draw the article's cover and charts (SVG) from results/summary.json and the run files.

  python3 charts.py OUT_DIR    then: rsvg-convert -o x.png x.svg
"""
import json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = Path(sys.argv[1])
S = json.loads((HERE / "results" / "summary.json").read_text())
FONT = "Helvetica, Arial, sans-serif"
MONO = "Menlo, Monaco, monospace"


def text(x, y, s, size=20, fill="#1d2330", anchor="start", weight="normal", font=FONT):
    s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return (f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" fill="{fill}" '
            f'text-anchor="{anchor}" font-weight="{weight}">{s}</text>')


def svg(w, h, body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">\n' \
           f'<rect width="{w}" height="{h}" fill="#ffffff"/>\n' + "\n".join(body) + "\n</svg>\n"


# Chart 1: pass rate with 95% interval, per config, render-table and all tasks.
rows = [("haiku, full prompt", "haiku-full"), ("haiku, terse prompt", "haiku-terse"),
        ("sonnet, terse prompt", "sonnet-terse")]
W, H, X0, X1 = 1200, 560, 330, 1120
body = [text(40, 50, "Pass rate with a 95% interval (n = 5 runs per task)", 28, weight="bold"),
        text(40, 84, "Dot = observed pass rate. Bar = Wilson 95% confidence interval.", 18, "#5b6475")]
for i in range(0, 101, 25):
    x = X0 + (X1 - X0) * i / 100
    body += [f'<line x1="{x}" y1="110" x2="{x}" y2="{H - 50}" stroke="#e3e6ec"/>',
             text(x, H - 22, f"{i}%", 16, "#5b6475", "middle")]
y = 140
for group, suffix in [("render-table (5 runs)", "render-table"), ("all 3 tasks (15 runs)", "ALL")]:
    body.append(text(40, y, group, 20, weight="bold"))
    y += 40
    for name, label in rows:
        s = S[f"{label} / {suffix}"]
        lo, hi = s["ci95"]
        xa, xb, xp = (X0 + (X1 - X0) * v for v in (lo, hi, s["pass_rate"]))
        color = "#2f7d4f" if s["pass_rate"] == 1 else "#c0392b"
        body += [text(60, y + 6, name, 19),
                 f'<line x1="{xa:.1f}" y1="{y}" x2="{xb:.1f}" y2="{y}" stroke="{color}" stroke-width="6" stroke-linecap="round" opacity="0.35"/>',
                 f'<circle cx="{xp:.1f}" cy="{y}" r="9" fill="{color}"/>',
                 text(X1 + 10, y + 6, f"{s['passed']}/{s['runs']}", 18, color, weight="bold")]
        y += 42
    y += 24
(OUT / "pass-rate-ci.svg").write_text(svg(W, H, body))

# Chart 2: terse render-table runs, hidden tests passed, split by "read SPEC.md".
runs = [json.loads(p.read_text()) for p in sorted(HERE.glob("results/*-terse/render-table-*.json"))]
W, H = 1200, 520
body = [text(40, 50, "render-table, terse prompt: 10 runs, two outcomes", 28, weight="bold"),
        text(40, 84, "Hidden tests passed per run (of 18). Green = the agent's reply mentions SPEC.md.", 18, "#5b6475")]
bw, gap, base, top = 80, 22, 440, 150
for j, r in enumerate(runs):
    x = 70 + j * (bw + gap)
    h = (base - top) * r["tests_passed"] / r["tests_total"]
    read = "SPEC.md" in r["reply"]
    color = "#2f7d4f" if read else "#c0392b"
    body += [f'<rect x="{x}" y="{base - h:.1f}" width="{bw}" height="{h:.1f}" fill="{color}" rx="4"/>',
             text(x + bw / 2, base - h - 10, f"{r['tests_passed']}/18", 18, color, "middle", "bold"),
             text(x + bw / 2, base + 26, r["label"].split("-")[0], 16, "#5b6475", "middle"),
             text(x + bw / 2, base + 48, f"run {r['run']}", 16, "#5b6475", "middle")]
body.append(f'<line x1="60" y1="{base}" x2="{70 + len(runs) * (bw + gap)}" y2="{base}" stroke="#1d2330"/>')
(OUT / "spec-or-not.svg").write_text(svg(W, H, body))

# Cover.
a, b, c = S["haiku-full / ALL"], S["haiku-terse / ALL"], S["sonnet-terse / ALL"]
body = [text(70, 150, "Tiny Eval Harness", 68, weight="bold"),
        text(70, 220, "for your coding agent", 44, "#3a4255"),
        text(70, 300, "hidden tests  ·  5 runs per task  ·  95% intervals  ·  $ per pass", 24, "#5b6475"),
        '<rect x="790" y="360" width="560" height="200" rx="18" fill="#17211d"/>',
        text(820, 405, "$ python3 harness.py tasks/*", 21, "#7fc79a", font=MONO)]
for k, (name, s) in enumerate([("haiku  full ", a), ("haiku  terse", b), ("sonnet terse", c)]):
    col = "#8ee0a6" if s["pass_rate"] == 1 else "#f2817a"
    body += [text(820, 450 + k * 36, name, 21, "#e8efe9", font=MONO),
             text(1030, 450 + k * 36, f"{s['passed']}/{s['runs']}", 21, col, font=MONO),
             text(1140, 450 + k * 36, f"${s['cost_per_pass']:.3f}", 21, "#f2c14e", font=MONO)]
body.append(text(70, 520, "One run is an anecdote. Five is a sample.", 30, "#1d2330", weight="bold"))
(OUT / "cover-1400x600.svg").write_text(svg(1400, 600, body))
print("wrote", *sorted(p.name for p in OUT.glob("*.svg")))
