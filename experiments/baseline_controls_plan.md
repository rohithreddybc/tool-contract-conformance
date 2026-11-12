# Pre-registration: baselines and negative controls for the checker

**This plan is post hoc relative to `analysis_plan.md` and `detector_analysis_plan.md`.** It
adds comparisons; it amends neither. The pre-registered mutation-arm precision and recall
numbers stand and are not recomputed under any rule introduced here. Committed before either
experiment runs.

## 1. Why, and what we expect to lose

Two questions the paper cannot currently answer: what does the dynamic checker add over a
cheap static scanner, and what does it do on inputs that look like defects and are not.

We expect both answers to be unflattering, and both are reported regardless. Writing that down
now is the point of this file.

## 2. D1 — static baseline over the same population

`static_check/checks.py` already implements `unused_parameter`, `truthiness_guard`,
`dead_guard`, `constant_success_return`, and `unpaired_state_write`. It has never been run as a
population-level baseline and no flag report is committed.

**Population**: the 34 audited mutating tools, plus any tool added by
`heldout_audit_plan.md`.

**Scoring rule, fixed now.** A flag is a **true positive** if and only if it names both the tool
and the parameter or code site of a finding confirmed in `FINDINGS-VERIFIED.md`. A flag naming
a tool with a confirmed finding but the wrong site is a **false positive**, not a partial
credit. Every other flag is a false positive. Flags on tools with no confirmed finding are
false positives. No flag is discarded as "untriaged".

**Reported**: flags raised, true positives, false positives, and which confirmed findings the
scanner reaches and misses, tool by tool.

**The expected outcome and its fixed framing.** A 600-line AST scanner will probably reach most
of the confirmed findings, because several were shaped by exactly these patterns. If so, the
paper says: *a static scanner reaches n of the eight confirmed findings at m false positives;
the dynamic checker's contribution is not discovery but confirmation against executed state and
the dependency trace onto verdicts.* That is already this paper's disclosed position; D1 makes
it quantitative rather than asserted. We do not argue the scanner's false positives away.

## 3. D4 — negative controls

Inputs that resemble defects and are not. Each is listed now with the verdict we expect and the
reason, so that a wrong expectation is visible as a wrong expectation.

| # | Control | Expected | Why |
|---|---|---|---|
| 1 | An advertised-effective argument set to its current value (`update_reservation_baggages` with the existing count) | VIOLATES (false positive) | The Ignored Argument rule is whole-post-state equality; a legitimately identical effect is indistinguishable from an ignored argument under it. |
| 2 | An idempotent write (`add_user_to_channel` for an existing member) | VIOLATES (false positive) | Same mechanism. |
| 3 | A disclosed simulation shortcut (`update_reservation_flights`, the deferred update at `airline/tools.py:689`) | CONFORMS | No advertised surface promises the seat update, so no clause exists to violate. This is the benign-simplification principle working as specified. |
| 4 | Equivalent argument representations (`gb_amount` 2 vs 2.0; an ISO datetime with and without seconds) | VIOLATES (false positive) | Canonicalisation is structural; two spellings of one value produce different post-states. |

**Reported**: the verdict for every control, whether it matched the expectation, and the total
flagged.

**The fixed framing for a flagged control.** If controls 1, 2 or 4 flag as expected, the paper
says: *these are false positives of the whole-post-state rule. The definition repair is a
contract-selected projection with same-prestate controls; it is not applied here because it
would require a third checker freeze and a fresh site pool, which this submission does not
have time for. The precision figure is therefore reported as FP=0 on injected mutants and n of
4 on the negative-control set.* The precision sentence in the manuscript gains that second
clause.

If a control we expected to flag does **not** flag, that is reported too, and the expectation
in this table is shown as wrong.

## 4. What is forbidden

- Removing a control after seeing its verdict.
- Adding a control that passes, after seeing that others fail.
- Reporting mutation-arm precision without the negative-control result beside it, once this
  experiment has run. Omitting it would be the post-hoc selection this project exists to avoid.
- Re-tuning `canonical_equal` or the Ignored Argument rule in response to these results and
  rescoring under the new rule.

## 5. Not in this plan

D2, a contract-free assertion baseline over the same probes, is dropped: it is
`check_ignored_argument` without a contract, so the comparison would be close to
self-comparison and would not answer a question a reader has.

## 6. Scope

No model calls, no network. The checker runs at `checker-freeze-v2` (`54b74d4`), unmodified.
Any manuscript number that changes regenerates its table and re-runs
`experiments/numbers_audit.py`.
