# Pre-registration: what the dependency trace covers, and an independent check on it

**This plan is post hoc relative to `analysis_plan.md` and `detector_analysis_plan.md`.** It
adds a validation and a terminology decision; it amends neither. Committed before any change
to `analysis/score_at_risk.py` and before any annotation is collected.

## 1. The problem this addresses

`analysis/score_at_risk.py` decides which task verdicts read state a defective tool controls.
Nothing independent checks that decision: the same author wrote the extractor and judged what
it ought to find. The paper calls the result a bound, which asserts an over-approximation, and
an over-approximation claim needs either a soundness argument or a measurement.

## 2. The terminology decision, made now and not contingent on the result

The manuscript is changed **before** the comparison in §4 is run, so that a favourable
comparison cannot be used to keep the stronger word.

Unless the soundness conditions in §3 are established, "score-at-risk" becomes **candidate task
dependencies** everywhere it appears: the abstract, §IV-C, Table V's header and caption, and
`paper/main.md`. The word "bound" is used only where §3's conditions hold and are stated.

## 3. Supported evaluator forms, declared now

The extractor harvests attribute names syntactically and resolves helpers by name to depth 3
(`transitive_read_profile`). It is an over-approximation **only** for evaluators written in
these forms:

- Attribute access rooted at `pre`/`post` with constant or comprehension-bound subscripts.
- Dotted string constants naming state paths.
- Helper calls resolvable by bare name within three hops inside the indexed module.

It is **not** sound for: computed attribute access (`getattr`, non-literal subscript keys),
helpers deeper than three hops or outside the module index, and whole-object comparisons such
as a structural diff over the entire environment.

**Conservative fallback, fixed now.** Any evaluator read the walker cannot resolve sets
`unresolved_reads = True` on that task row and forces `at_risk = True` with confidence
`unresolved`. Unresolvable means unknown, and unknown counts as at risk. This can only widen
the reported population, never narrow it.

## 4. The independent check

**Population: all of it.** Every evaluator function reachable from the audited tools —
tau2 telecom's 4 assistant-side assertion functions, AgentDojo banking's 16 and travel's 20
`utility` methods, roughly 40 in total. No sampling.

**Annotator.** A second reader, not the author of the extractor. Preferred: Zichong Wang.
Fallback: a blind model session given only the annotation instructions and the function
sources, disclosed in the paper as such, and labelled as weaker evidence than a human reader.

**Instructions given to the annotator**, fixed now: for each function, list the state fields
whose value could change that function's verdict. Do not read `score_at_risk.py`. Do not read
the findings. Work from the evaluator source alone.

**Comparison.** Per function, the extractor's field set against the annotator's. The full
disagreement list is reported — every function where the two differ, with the direction
(extractor missed / extractor over-collected).

**No coefficient.** No kappa, no agreement rate, no interval. An exhaustive comparison over a
complete population has no sampling distribution to summarise, and a coefficient computed over
40 hand-labelled items with a post-hoc rule is the exact defect behind a prior rejection of
this author's work. The disagreement list is the result.

## 5. What is forbidden

- Adjusting the fallback in §3 after seeing the comparison. Disagreements are **reported**, not
  repaired. If the comparison shows the extractor misses a form, that goes in Threats and in
  the supported-forms list; the code is not tuned to close it for this submission.
- Re-running the annotation with different instructions if the first result is unfavourable.
- Reverting §2's terminology change because the comparison came back well.
- Dropping functions the annotator found hard.

## 6. Interpretations, written before the data

| Outcome | What the paper says |
|---|---|
| No disagreements | The extractor's field sets match an independent reading on every evaluator in the population. Stated as exactly that, over 40 functions, with no extrapolation to evaluators outside it. |
| Extractor over-collects on some functions | The over-approximation is confirmed in the direction claimed, and the specific functions are named. This supports "bound" for the supported forms. |
| Extractor **misses** reads on some functions | The over-approximation claim fails for those forms. Those functions are named, the rows are reported as candidates, and the supported-forms list in §3 is corrected to exclude the form. This is the outcome that most weakens the paper and it is reported in the same detail as any other. |
| Annotator disagrees with themselves or finds the task ill-defined | Reported as a limitation of the annotation instrument, with the instructions as written. |

## 7. Two known defects this plan also settles

- **P1-08**: AgentDojo travel `UserTask0.utility` is a mixed oracle — one state conjunct
  (`reservation.end_time`) and one transcript conjunct. The row is footnoted to say the count
  is a field match on the state conjunct only, and that the field is reached by a
  non-defective tool.
- **P1-10**: the MedAgentBench population label is restated so its denominators agree: 300
  cases, of which 150 are query tasks with no write component.

## 8. Scope

No model calls for the extractor work. Deterministic. Any count change regenerates
`report/score_at_risk.jsonl`, Table V, `paper/main.md`, and re-runs `experiments/numbers_audit.py`.
