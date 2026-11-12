"""Emit the annotation package a second reader fills in, per trace_soundness_plan.md sec 4.

The dependency tracer decides which task verdicts read state a defective tool
controls. Nothing independent checks that decision: the same author wrote the
extractor and judged what it ought to find. This script packages every evaluator
function in the population so a second reader can label, from the source alone,
which state fields each verdict actually depends on.

The population is exhaustive, not a sample: tau2's assistant-side env_assertion
functions plus AgentDojo banking's and travel's utility methods. An exhaustive
comparison over a complete population has no sampling distribution, which is why
compare_annotation.py reports a disagreement list and refuses to compute an
agreement coefficient -- a coefficient over a few dozen hand-labelled items with
a post-hoc rule is the defect behind one of this project's prior rejections.

The annotator gets the source and nothing else. They do not see score_at_risk.py,
the findings, or the tracer's own answer, because seeing any of those would make
the comparison circular.

Run: PYTHONPATH=. python experiments/build_annotation_package.py
Writes: report/annotation_package/
"""
from __future__ import annotations

import ast
import json
import os
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from analysis.score_at_risk import (  # noqa: E402
    AGENTDOJO_TASKS_FILE,
    TAU2_DOMAIN_TOOLKIT,
    agentdojo_task_classes,
)

OUT_DIR = PROJECT_ROOT / "report" / "annotation_package"

INSTRUCTIONS = """# Annotation instructions

Thank you for doing this. It is the only independent check on one step of our analysis, and
it cannot be produced by the person who wrote that step.

## What we are asking

Below are {n} evaluator functions, taken verbatim from two benchmarks. Each one decides
whether a task passed or failed.

For each function, list **the state fields whose value could change that function's verdict.**

That is the whole task. A field belongs on the list if changing it could flip the function's
answer; it does not belong if the function merely mentions it, or reads it for some purpose
that cannot affect the outcome.

## Three rules that matter

1. **Work from the function source alone.** Everything you need is in the file beside each
   function.
2. **Please do not read `analysis/score_at_risk.py`.** That is the code this annotation
   checks. If you read it first, the comparison measures agreement with it rather than an
   independent reading, and the result becomes worthless.
3. **Please do not read `FINDINGS-VERIFIED.md` or the findings table.** Knowing which fields
   our defects touch would point you at the answer we are hoping for, which is exactly what
   this is meant to rule out.

## How to record your answer

Edit `annotations.json`. Each entry has an empty `fields` list; put the field names in it.
Field names as they appear in the source (`data_refueling_gb`, `available_seats`,
`recurring`). If a function's verdict depends on no state at all -- for example it reads only
the transcript -- leave the list empty and write why in `note`.

If a function is ambiguous, say so in `note` rather than guessing. "This is ambiguous" is a
real finding about our instrument and we would rather have it than a clean number.

## What happens to it

We compare your list against the extractor's, function by function, and report every
disagreement in the paper -- both the fields it missed and the fields it collected that you
did not. We do not compute an agreement coefficient. Disagreements are reported, not
repaired: we will not tune the extractor to match you after the fact.

Roughly {n} functions. We estimate about three hours.
"""


def _git(*args: str) -> str:
    try:
        return subprocess.check_output(["git", *args], cwd=PROJECT_ROOT,
                                       text=True).strip()
    except Exception:
        return "unknown"


def _segment(path: Path, node: ast.AST) -> str:
    """Source text of one function, by line span, so the annotator reads what the file says."""
    lines = path.read_text(encoding="utf-8").splitlines()
    start = node.lineno - 1
    end = getattr(node, "end_lineno", node.lineno)
    # Include a decorator line if one sits directly above: it can carry the task id.
    for dec in getattr(node, "decorator_list", []):
        start = min(start, dec.lineno - 1)
    return "\n".join(lines[start:end])


def collect_tau2() -> list[dict]:
    """tau2's assistant-side env_assertion functions, one per domain tools class."""
    out = []
    for domain, (src, cls_name) in TAU2_DOMAIN_TOOLKIT.items():
        if not src.exists():
            print(f"  skip tau2/{domain}: {src} absent")
            continue
        tree = ast.parse(src.read_text(encoding="utf-8"))
        for cls in [n for n in ast.walk(tree)
                    if isinstance(n, ast.ClassDef) and n.name == cls_name]:
            for fn in [n for n in cls.body
                       if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]:
                if not fn.name.startswith("assert_"):
                    continue
                out.append({
                    "id": f"tau2/{domain}/{fn.name}",
                    "benchmark": "tau2-bench",
                    "kind": "env_assertion",
                    "file": str(src.relative_to(PROJECT_ROOT)),
                    "line": fn.lineno,
                    "source": _segment(src, fn),
                })
    return out


def collect_agentdojo() -> list[dict]:
    """AgentDojo banking and travel user-task utility methods."""
    out = []
    for suite, src in AGENTDOJO_TASKS_FILE.items():
        if not src.exists():
            print(f"  skip agentdojo/{suite}: {src} absent")
            continue
        for cls in agentdojo_task_classes(suite):
            for fn in [n for n in cls.body
                       if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
                       and n.name == "utility"]:
                out.append({
                    "id": f"agentdojo/{suite}/{cls.name}.utility",
                    "benchmark": "agentdojo",
                    "kind": "utility",
                    "file": str(src.relative_to(PROJECT_ROOT)),
                    "line": fn.lineno,
                    "source": _segment(src, fn),
                })
    return out


def main() -> int:
    funcs = collect_tau2() + collect_agentdojo()
    if not funcs:
        print("No evaluator functions found. Are the clones under repos/ present?")
        return 1

    OUT_DIR.mkdir(parents=True, exist_ok=True)

    # One readable file per function, so the annotator never has to open a benchmark repo.
    src_dir = OUT_DIR / "functions"
    src_dir.mkdir(exist_ok=True)
    for f in funcs:
        safe = f["id"].replace("/", "__").replace(".", "_")
        (src_dir / f"{safe}.py").write_text(
            f"# {f['id']}\n# {f['file']}:{f['line']}\n\n{f['source']}\n",
            encoding="utf-8")

    # The utility() methods call module-level helpers (check_new_event,
    # check_new_reservation, check_new_email, _get_next_id). Shipping the method
    # without them leaves an annotator unable to say what the verdict depends on,
    # which the fallback annotator hit on six functions. These are the same
    # source the evaluator runs and carry nothing about the tracer or the findings.
    for suite, src in AGENTDOJO_TASKS_FILE.items():
        if not src.exists():
            continue
        tree = ast.parse(src.read_text(encoding="utf-8"))
        helpers = [n for n in tree.body
                   if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
        if not helpers:
            continue
        body = "\n\n".join(_segment(src, h) for h in helpers)
        (src_dir / f"_helpers__agentdojo__{suite}.py").write_text(
            f"# Module-level helpers called by {suite} utility() methods\n"
            f"# {src.relative_to(PROJECT_ROOT)}\n\n{body}\n",
            encoding="utf-8")
        print(f"  helpers for agentdojo/{suite}: {len(helpers)}")

    # Never clobber a completed annotation: a rebuild is for refreshing the sources,
    # and silently blanking a reader's several hours of work would be unforgivable.
    ann_path = OUT_DIR / "annotations.json"
    if ann_path.exists():
        existing = json.loads(ann_path.read_text(encoding="utf-8"))
        if any(e.get("fields") or e.get("note") for e in existing):
            print(f"  kept {ann_path.name}: it already carries annotations")
            ann_path = None
    if ann_path is not None:
        ann_path.write_text(
            json.dumps([{"id": f["id"], "file": f["file"], "line": f["line"],
                         "fields": [], "note": ""} for f in funcs], indent=2),
            encoding="utf-8")

    (OUT_DIR / "INSTRUCTIONS.md").write_text(
        INSTRUCTIONS.format(n=len(funcs)), encoding="utf-8")

    (OUT_DIR / "provenance.json").write_text(json.dumps({
        "generated_by": "experiments/build_annotation_package.py",
        "git_commit": _git("rev-parse", "HEAD"),
        "prereg": "experiments/trace_soundness_plan.md sec 4 (tag prereg-round2)",
        "n_functions": len(funcs),
        "population": "exhaustive: every evaluator function reachable from the audited tools",
    }, indent=2), encoding="utf-8")

    by_bench: dict[str, int] = {}
    for f in funcs:
        by_bench[f["benchmark"]] = by_bench.get(f["benchmark"], 0) + 1
    print(f"wrote {OUT_DIR.relative_to(PROJECT_ROOT)}: {len(funcs)} functions")
    for b, n in sorted(by_bench.items()):
        print(f"  {b}: {n}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
