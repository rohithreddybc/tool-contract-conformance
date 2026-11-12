"""Compare a second reader's annotation against the tracer, per trace_soundness_plan.md sec 4.

Emits a disagreement list, function by function, in both directions: fields the
extractor missed, and fields it collected that the annotator did not.

It computes no agreement coefficient, and this is deliberate rather than an
omission. The population is exhaustive -- every evaluator function reachable from
the audited tools -- so there is no sampling distribution for a coefficient to
summarise, and a kappa over a few dozen hand-labelled items with a rule chosen
after the fact is precisely the defect behind one of this project's prior
rejections. The plan forbids one by name. If you want a single number out of
this, the honest one is the count of functions that disagree, which is printed.

Disagreements are REPORTED, not repaired. The plan forbids tuning the extractor
to match the annotation after seeing it; a form the extractor misses goes into
the supported-forms list and into Threats, not into a patch.

Run: PYTHONPATH=. python experiments/compare_annotation.py [annotations.json]
Writes: report/annotation_comparison.md and report/annotation_comparison.json
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from analysis.score_at_risk import (  # noqa: E402
    AGENTDOJO_TASKS_FILE,
    _module_function_index,
    agentdojo_task_classes,
    agentdojo_task_profile,
    tau2_assertion_read_profile,
)

PKG = PROJECT_ROOT / "report" / "annotation_package"
OUT_MD = PROJECT_ROOT / "report" / "annotation_comparison.md"
OUT_JSON = PROJECT_ROOT / "report" / "annotation_comparison.json"


def _git(*args: str) -> str:
    try:
        return subprocess.check_output(["git", *args], cwd=PROJECT_ROOT, text=True).strip()
    except Exception:
        return "unknown"


def extractor_fields(fid: str) -> tuple[frozenset, bool]:
    """What the tracer says this function reads, plus its unresolved flag.

    Returns (fields, unresolved). `unresolved` is the sec-3 conservative fallback: the walker
    met a form it cannot resolve, so the row is forced at-risk. A function flagged unresolved
    is reported separately, because a disagreement there says something different -- the
    extractor already admits it does not know.
    """
    kind, suite, name = fid.split("/", 2)
    if kind == "tau2":
        prof = tau2_assertion_read_profile(suite, name)
        return frozenset(prof.attribute_names), bool(prof.unresolved)
    if kind == "agentdojo":
        # agentdojo_task_profile takes the task's ClassDef node and the suite module's helper
        # index, and returns a plain dict -- the same two inputs build_agentdojo_rows() hands it,
        # so the comparison profiles each utility() exactly as the ledger did.
        cls_name = name.split(".")[0]
        cls = next((c for c in agentdojo_task_classes(suite) if c.name == cls_name), None)
        if cls is None:
            raise KeyError(f"no task class {cls_name!r} with a utility() in {AGENTDOJO_TASKS_FILE[suite]}")
        helper_index = _module_function_index(str(AGENTDOJO_TASKS_FILE[suite]))
        prof = agentdojo_task_profile(cls, helper_index)
        return frozenset(prof["attribute_names"]), bool(prof["unresolved"])
    raise ValueError(f"unrecognised annotation id kind {kind!r} in {fid!r}")


def main() -> int:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else PKG / "annotations.json"
    if not path.exists():
        print(f"No annotation file at {path}.")
        print("Run experiments/build_annotation_package.py, then have a second reader fill it in.")
        return 1

    ann = json.loads(path.read_text(encoding="utf-8"))
    filled = [a for a in ann if a.get("fields") or a.get("note")]
    if not filled:
        print(f"{path} has no annotations yet: every `fields` list is empty and no `note` is set.")
        print("Nothing to compare. This is not a result; it means the annotation has not happened.")
        return 1

    rows, n_disagree, n_unresolved, n_blank = [], 0, 0, 0
    for a in ann:
        fid = a["id"]
        # No fields and no note is not an answer: it is a function the reader has not
        # reached. Scoring it as "depends on no state" would quietly turn an unfinished
        # annotation into agreement in the direction we are claiming.
        if not a.get("fields") and not (a.get("note") or "").strip():
            n_blank += 1
            rows.append({"id": fid, "unanswered": True})
            continue
        try:
            ex, unresolved = extractor_fields(fid)
        except Exception as exc:  # a function the tracer cannot profile is itself reportable
            rows.append({"id": fid, "error": f"{type(exc).__name__}: {exc}"})
            continue
        human = frozenset(a.get("fields") or [])
        missed = sorted(human - ex)        # annotator found it, extractor did not
        over = sorted(ex - human)          # extractor collected it, annotator did not
        agree = not missed and not over
        if not agree:
            n_disagree += 1
        if unresolved:
            n_unresolved += 1
        rows.append({
            "id": fid, "annotated": sorted(human), "extractor": sorted(ex),
            "extractor_missed": missed, "extractor_over_collected": over,
            "agree": agree, "extractor_unresolved": unresolved,
            "note": a.get("note", ""),
        })

    scored = [r for r in rows if "error" not in r and not r.get("unanswered")]
    lines = [
        "# Annotation comparison: extractor against an independent reader",
        "",
        f"Generated by `experiments/compare_annotation.py` at commit `{_git('rev-parse', 'HEAD')}`.",
        "Pre-registered in `experiments/trace_soundness_plan.md` sec 4 (tag `prereg-round2`).",
        "",
        "Population is exhaustive: every evaluator function reachable from the audited tools.",
        "No agreement coefficient is computed. The plan forbids one, because an exhaustive",
        "comparison has no sampling distribution and a coefficient over a few dozen items with",
        "a post-hoc rule is the defect behind a prior rejection of this work. The disagreement",
        "list below is the result.",
        "",
        "## Totals",
        "",
        f"- Functions compared: **{len(scored)}** of {len(ann)}",
        f"- Functions left unanswered by the annotator: **{n_blank}**",
        f"- Functions where the two agree exactly: **{len(scored) - n_disagree}**",
        f"- Functions that disagree: **{n_disagree}**",
        f"- Functions the extractor already flags `unresolved`: **{n_unresolved}**",
        "",
        "## Disagreements",
        "",
    ]
    if n_disagree == 0:
        lines += ["None. The extractor's field set matches the independent reading on every",
                  "function in the population.", ""]
    else:
        lines += ["| Function | Extractor missed | Extractor over-collected | unresolved |",
                  "|---|---|---|---|"]
        for r in scored:
            if r["agree"]:
                continue
            lines.append("| `%s` | %s | %s | %s |" % (
                r["id"],
                ", ".join(f"`{x}`" for x in r["extractor_missed"]) or "--",
                ", ".join(f"`{x}`" for x in r["extractor_over_collected"]) or "--",
                "yes" if r["extractor_unresolved"] else "no"))
        lines.append("")
        lines += [
            "A field under **Extractor missed** is the serious direction: the over-approximation",
            "claim fails for whatever form that function is written in, and those forms leave the",
            "supported list in sec 3 of the plan. Over-collection is the claimed direction and",
            "widens the reported population.", ""]

    errs = [r for r in rows if "error" in r]
    if errs:
        lines += ["## Functions the extractor could not profile", ""]
        lines += [f"- `{r['id']}`: {r['error']}" for r in errs] + [""]

    OUT_MD.write_text("\n".join(lines), encoding="utf-8")
    OUT_JSON.write_text(json.dumps(
        {"git_commit": _git("rev-parse", "HEAD"), "n_compared": len(scored),
         "n_disagree": n_disagree, "n_unresolved": n_unresolved, "rows": rows},
        indent=2), encoding="utf-8")

    if n_blank:
        print(f"NOTE: {n_blank} of {len(ann)} functions are unanswered and were "
              f"excluded. This annotation is incomplete.")
    print(f"compared {len(scored)} functions: {n_disagree} disagree, {n_unresolved} unresolved, "
          f"{len(errs)} could not be profiled")
    print(f"wrote {OUT_MD.relative_to(PROJECT_ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
