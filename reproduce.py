"""Offline reproduction driver. Equivalent to `make reproduce-results`, for
platforms without make.

Runs, in order: contract validation, table re-derivation, the numbers audit,
and the test suite. No network access, no API keys, and no model calls are
required or made. Exits non-zero on the first failing step.
"""

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def contracts():
    paths = sorted(
        p for d in ("contracts", "contracts_annotator_b")
        for p in (ROOT / "spec" / d).rglob("*.yaml")
    )
    return [str(p) for p in paths]


STEPS = [
    ("contract validation (offline subset)",
     [sys.executable, "spec/validate.py", *contracts()]),
    ("generated tables",
     [sys.executable, "report/render.py", "--verify"]),
    # The score-at-risk ledger re-derives from the pinned clones and from
    # refsol.py, which MedAgentBench gates and this artifact does not
    # redistribute, so it cannot run on a bare checkout. `make tables-gated`
    # runs it once those are in place.
    ("numbers audit",
     [sys.executable, "experiments/numbers_audit.py"]),
    ("test suite",
     [sys.executable, "-m", "pytest", "tests", "-q"]),
]


def main():
    env = dict(os.environ, PYTHONPATH=str(ROOT), PYTHONUTF8="1")
    for name, cmd in STEPS:
        print(f"\n== {name} ==", flush=True)
        rc = subprocess.call(cmd, cwd=ROOT, env=env)
        if rc != 0:
            print(f"\nreproduce: FAILED at '{name}' (exit {rc})")
            return rc
    # Say what was not run, for the same reason `make tables` prints it: a reader who sees
    # only OK should not have to read this file to learn that one table was taken as
    # committed rather than re-derived.
    print("\nscore-at-risk rows: SKIPPED, read as committed; `make tables-gated` re-derives"
          " them and needs repos/ at the pinned commits plus repro/env/refsol.py")
    print("reproduce-results: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
