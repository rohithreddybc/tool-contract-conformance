"""Check that the positive-control F2 frame is the score-at-risk trace's exact_field set.

The paper says the 1,120 telecom tasks the positive controls run on are the same 1,120 tasks
Table V tags `exact_field`, and that every one of them grades on environment assertions alone.
Both are set comparisons over committed files plus the pinned task file; no model, no network.

Run from the repository root:  python experiments/frame_identity_check.py
Exit status is non-zero if either identity fails.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAR = os.path.join(ROOT, "report", "score_at_risk.jsonl")
PC = os.path.join(ROOT, "report", "positive_control.jsonl")
# The reward-basis half reads the task file at the pinned commit -- the same durable archive
# analysis/score_at_risk.py and experiments/ab_run.py read -- not repos/tau2, whose working
# tree is not held at c3398666 (static_baseline.py records the same convention). repos/tau2 is
# only a fallback for a checkout without the archive.
_TASKS_REL = os.path.join("data", "tau2", "domains", "telecom", "tasks.json")
_TASKS_CANDIDATES = (
    os.path.join(ROOT, ".tau2-src-c3398666", _TASKS_REL),
    os.path.join(ROOT, "repos", "tau2", _TASKS_REL),
)
TASKS = next((p for p in _TASKS_CANDIDATES if os.path.exists(p)), _TASKS_CANDIDATES[0])


def rows(path):
    with open(path, encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def main():
    sar = [r for r in rows(SAR) if r.get("domain") == "telecom" and r.get("kind") == "task_verdict"]
    exact = {r["task_id"] for r in sar if r["evaluator_read_site"]["confidence"] == "exact_field"}
    frame = {r["task_id"] for r in rows(PC) if r["finding_id"] == "F2"}
    print(f"exact_field rows: {len(exact)}; positive-control F2 tasks: {len(frame)}")
    ok = exact == frame
    print("identical:", ok)

    if os.path.exists(TASKS):
        with open(TASKS, encoding="utf-8") as fh:
            tasks = json.load(fh)
        basis = {t["id"]: tuple(t["evaluation_criteria"].get("reward_basis") or []) for t in tasks}
        bases = {basis.get(i, ("MISSING",)) for i in frame}
        print(f"task file: {os.path.relpath(TASKS, ROOT)}")
        print("reward bases across the frame:", sorted(bases))
        ok = ok and bases == {("ENV_ASSERTION",)}
    else:
        print("pinned tau2 source archive absent; reward-basis check skipped")

    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
