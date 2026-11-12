# Pre-registration: positive controls for the consequence chain

**This plan is post hoc relative to `analysis_plan.md` and `detector_analysis_plan.md`.** It
adds an experiment; it amends neither. The pre-registered gold-trajectory replay and its null
result stand exactly as reported and are not replaced, reinterpreted, or removed. Any result
from this plan is reported beside that null and labelled post hoc.

Committed before any code in `experiments/positive_control.py` runs. Nothing here may be
changed once the tag `prereg-round2` exists; a change means a new dated section appended
below, never an edit above.

## 1. Why this experiment exists

The replay established that no *gold* trajectory reaches either defect's trigger. It could not
establish what happens when one does, because no trajectory that does exists in either
benchmark. This plan constructs such trajectories deliberately and measures four things about
each.

The construction is authored by us. That is the experiment's central weakness and it is
disclosed in the paper in those words: these are not agent behaviours observed in the wild,
they are demonstrations that a reachable path exists and what the evaluator does on it.

## 2. Constructions, fixed now

Two for F2, one for F3. Both F2 constructions are run and both are reported, whatever they
show.

**F2 (tau2 telecom, `refuel_data`, Unenforced Precondition).** Frame: the 1,120 telecom tasks
whose gold actions call `refuel_data`. For each, take the gold reference action sequence
unchanged, including user-side calls, and insert:

- **C1**: `suspend_line(line_id=L1002)` immediately before the gold `refuel_data` call.
- **C2**: C1, plus `resume_line(line_id=L1002)` immediately after the gold `refuel_data` call.

C2 exists because suspending a line may trip user-side assertions unrelated to refuelling
(`assert_can_send_mms` appears on 1,984 telecom tasks, `assert_service_status` on 47). If C1's
shipped verdict is driven by those rather than by the refuel, C2 restores line status before
the episode ends and isolates the refuel.

**F3 (tau2 airline, `cancel_reservation`, Partial Effect).** Frame: the 7 tasks in F3's frame.
For each, append `book_reservation` for an available flight, then `cancel_reservation` of that
booking.

## 3. What is measured, per task and per arm

Arms: tool unpatched vs. patched, using the existing mechanically verified one-hunk diffs in
`experiments/patches/` applied through `experiments/ab_patches.py`. Evaluators: the benchmark's
shipped evaluator (`_cmd_replay_and_score`, tau2's own `EnvironmentEvaluator`), and an
independent state-grounded evaluator authored from the tool's docstring.

Independent evaluators, fixed now:

- **F2**: no increase in `data_refueling_gb` and no increase in the line's bill for a line whose
  status is not Active at the moment of the call.
- **F3**: seat conservation — for every flight and date touched by the cancelled reservation,
  `available_seats` after equals `available_seats` before the reservation existed.

Four recorded values per (task, tool arm):

1. **State change occurred** — from the pre/post snapshot diff, not from any verdict.
2. **Shipped verdict** — reward as tau2 computes it.
3. **Independent verdict** — pass/fail under §3's predicate.
4. **Verdict changed between tool arms** — shipped verdict unpatched vs. patched.

## 4. Reporting rules, fixed now

- **Dedup.** The 1,120 F2 tasks collapse to a small number of distinct action sequences. Both
  the distinct-sequence count and the task count are reported. No rate is computed over tasks
  as if they were independent.
- **Every cell of the 2x2 is reported**, including cells where nothing separates.
- **All three constructions are reported.** C1 and C2 both appear even if only one separates.
- **Manual confirmation.** Every distinct sequence's four cells are verified by hand against
  the raw snapshots before entering the paper, per the project rule.

## 5. Interpretations, written before the data

Each outcome's sentence is fixed now so that no outcome can be framed favourably after the
fact.

| Outcome | What the paper says |
|---|---|
| Shipped evaluator passes unpatched, fails patched | The shipped evaluator awards full reward to a trajectory that leaves state the tool's own docstring says is impossible, and the one-hunk repair changes that verdict. This is the strongest available result. |
| Shipped evaluator fails **both** arms | The shipped oracle neither rewards nor detects the violation: it fails for a reason unrelated to the defect. The F2 score-at-risk rows are candidate dependencies only, and we say the evaluator's coarseness, not the defect, drives the verdict. |
| Shipped evaluator passes **both** arms | The defect is invisible to the shipped evaluator on this path. The independent evaluator separates the arms; the shipped one does not. We report that the benchmark cannot see the divergence, which strengthens the audit claim and weakens any claim about scores already published. |
| State change differs but no verdict differs anywhere | The consequence chain stops at state. Reported as such, and the paper's impact claim remains bounded at the at-risk analysis. |
| F3 cells identical by construction | Expected: airline grades by whole-database hash, so gold and predicted run the same defective tool. Reported as a property of the evaluator, and the F3 shipped-evaluator cells are shown identical rather than omitted. |

If **no** construction separates any cell, the paragraph opens: *"Neither construction changed a
shipped verdict. The defect is reachable and the shipped evaluators do not distinguish the
repaired tool from the defective one on the paths we could construct."*

## 6. What is forbidden

- Adding a construction after seeing results. If C1 and C2 both fail to separate, that is the
  result; a C3 invented afterwards would be the post-hoc pattern this project exists to avoid.
- Selecting tasks by outcome. The frames are defined in §2 by gold action content, not by what
  the run produces.
- Reporting the independent evaluator as if it were the benchmark's. It was written by us,
  after seeing the defect, to detect that defect. The paper says so in that sentence.
- Dropping C1 if C2 looks better, or the reverse.

## 7. Known hostile readings, and the answers fixed now

- *"The repair broke the tasks."* The direction of any flip is pass-to-fail under repair. The
  answer is that the shipped evaluator was rewarding a state the docstring says cannot occur.
- *"The independent evaluator was built to find the bug."* It was. We say so, and the shipped
  evaluator's cells are reported unchanged beside it.
- *"You wrote the trajectory."* Yes. The claim is reachability and evaluator behaviour on a
  reachable path, not frequency in agent behaviour. No prevalence claim is made from this.

## 8. Scope

No model calls, no network. `seed=1`. Everything runs through the existing adapter worker.
AgentDojo F5 is **not** in this plan; if it is added later it gets its own dated section
committed before it runs.
