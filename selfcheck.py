"""Test the tests: hidden tests must fail on starter/ and pass on reference/. No agent calls."""
import shutil, sys, tempfile
from pathlib import Path

from harness import hidden_tests

ok = True
for task in sorted([*Path("tasks").iterdir(), *Path("tasks-round1").iterdir()]):
    for src, want in [("starter", False), ("reference", True)]:
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp) / "work"
            shutil.copytree(task / "starter", work)
            shutil.copytree(task / src, work, dirs_exist_ok=True)
            r = hidden_tests(task, work)
        good = r["passed"] == want
        ok &= good
        print(f"{task.name:22} {src:10} {r['tests_passed']}/{r['tests_total']} {'ok' if good else 'WRONG'}")
sys.exit(0 if ok else 1)
