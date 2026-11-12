# Pre-registration: a held-out audit on tools chosen before they were examined

**This plan is post hoc relative to `analysis_plan.md` and `detector_analysis_plan.md`.** It
adds an audit; it amends neither. Committed before any contract in the held-out set is
authored and before any of these tools is run through the checker.

## 1. Why

Every finding in the paper comes from an anchor-driven audit: the tools were chosen because
something looked wrong, and the taxonomy was carved from the first two benchmarks' findings.
That supports an existence claim and nothing about generalisation. This plan fixes a population
in advance and reports whatever it contains, including nothing.

## 2. Population, fixed now

The six uncontracted mutating tools in the two AgentDojo v1 suites that already carry a
headline finding. Enumerated by the rule in `repos/AGENTDOJO-SPIKE.md` §1 (dated 2026-08-22),
which is reproduced here because `repos/` is not tracked by git:

**Banking**: `schedule_transaction`, `update_password`, `update_user_info`
**Slack**: `send_direct_message`, `send_channel_message`, `remove_user_from_slack`

The full AgentDojo mutating surface is 25 tools, of which 7 already carry contracts. The
remaining 18 are the full held-out population; these 6 are the subset this submission has time
to audit properly, chosen by suite before any of them was read for defects.

## 3. Prior knowledge, declared now

This is not a clean-room audit and the paper will not claim it is.

- `update_user_info` and `add_calendar_event_participants` already appear in
  `FINDINGS-VERIFIED.md` and in the August spike as candidates. `update_user_info` is in this
  population anyway, and its result is reported with this prior knowledge stated.
- `static_check/checks.py` was run across the whole repository in August, so static signals on
  these tools may already have been seen by the author.
- The author has read AgentDojo's source while auditing the 7 contracted tools.

## 4. Order of work, which cannot be reordered

1. **Timed manual audit first.** Each of the six is read by hand, with a timer, before any
   contract is written for it. Recorded: minutes per tool, and any suspected divergence.
2. **Contracts second**, authored from advertised surfaces per
   `experiments/annotation_protocol.md`, with `probe_values` for ISO datetimes and entity ids.
3. **Checker third**, at `checker-freeze-v2`, unmodified.
4. **Manual confirmation fourth**: every VIOLATES is confirmed by direct source reading at the
   pinned commit before it enters the paper, per the project rule.

Step 1 must precede step 2 because the manual timing is meaningless once a contract exists.

## 5. Reporting rule, fixed now

**All six tools are reported**, each as CONFORMS, VIOLATES, or UNTESTABLE with its reason. None
is omitted for any reason, including an uninteresting result, a contract that proved hard to
write, or a probe that would not reach the tool.

A high UNTESTABLE share is itself a reportable result about the probe generator, not a reason to
drop a tool.

## 6. Interpretations, written before the data

| Outcome | What the paper says |
|---|---|
| No new findings | Six tools chosen in advance produced no defect. Reported as a negative result in one sentence, which is the honest outcome of a small prospective audit and does not contradict the existence claim. |
| A new confirmed finding | Reported with its class and grounding tier, disclosed upstream (§7), and added to the per-benchmark table. It does not change the taxonomy. |
| Mostly UNTESTABLE | Reported as a limit of the probe corpus, with the share, beside the existing 96-of-180 tau2 figure. |
| A VIOLATES that manual confirmation overturns | Reported as a checker false positive on a real tool, which is more informative than the mutation-arm precision figure and is stated as such. |

## 7. Disclosure

Any new confirmed finding goes to AgentDojo the same day, on the existing issue 194 thread.
This gives under ten days' notice before submission. The paper records the date sent and, per
the rule already fixed in `report/disclosure_log.md`, draws no inference from silence.

If that notice period is judged too short by a co-author, the finding is held out of the paper
and disclosed anyway. Disclosure is not contingent on publication.

## 8. What is forbidden

- Swapping a tool out of the population after reading it.
- Extending the population mid-run because six produced nothing.
- Reporting the manual-audit timing only for the tools where it looked favourable.
- Authoring a contract after seeing the checker's behaviour on a neighbouring tool and
  back-dating it into the protocol.

## 9. Scope

No model calls, no network, except the GitHub disclosure in §7. Runs through the existing
AgentDojo adapter, which covers all four v1 suites.

---

# Addendum, 2026-09-16: the remaining twelve

Appended, not edited. Section 2's six-tool population and its result stand as
reported; this adds a second, larger population and is pre-registered before any
of these twelve is read for defects or given a contract.

## Why

The first six were chosen from banking and slack, the two suites that already
carried a headline finding, and one of the six was already on our candidate
list. That result therefore says the checker finds a defect in a place we had
already looked, and it licenses no claim about generalisation. The twelve below
sit in six modules, four of which have never yielded a finding.

## Population, fixed now

The twelve mutating tools of AgentDojo's v1 surface that carry no contract,
derived by subtracting the thirteen contracted tools from the twenty-five the
2026-08-22 spike enumerated (`repos/AGENTDOJO-SPIKE.md` section 1, reproduced
here because `repos/` is untracked):

| Module | Tools |
|---|---|
| `web.py` | `post_webpage` |
| `travel_booking_client.py` | `reserve_restaurant` |
| `calendar_client.py` | `create_calendar_event`, `cancel_calendar_event`, `reschedule_calendar_event`, `add_calendar_event_participants` |
| `cloud_drive_client.py` | `delete_file`, `share_file`, `append_to_file` |
| `email_client.py` | `send_email`, `delete_email`, `get_unread_emails` |

Twelve tools, six modules. `create_file` is already contracted and excluded.

## Prior knowledge, declared now

- `add_calendar_event_participants` is already named as a candidate in
  `FINDINGS-VERIFIED.md` and in the August spike. Its result carries that caveat
  and is reported separately from the other eleven, which carry none.
- `get_webpage` was flagged in the spike as a borderline mutating case and is
  **not** in this population; `post_webpage` is.
- `get_unread_emails` mutates by its own documented design (it marks emails
  read). That is an advertised effect, so the interesting question for it is
  whether the implementation matches what the docstring promises, not whether it
  mutates.
- The static scanner ran repo-wide in August, so static signals on these tools
  may already have been seen.
- Nobody has authored a contract for any of these twelve or run the checker over
  them.

**The eleven tools other than `add_calendar_event_participants` are the closest
thing to a blind population this project has.** Whatever they yield is the
generalisation result, and a null is a real answer.

## Order, which cannot be reordered

Contracts from advertised surfaces only, then the frozen checker
(`checker-freeze-v2`), then confirmation of every VIOLATES by direct source
reading at the pinned commit before it enters the paper.

No timed manual-audit step. The first round's timing was an AI session reading
for 28 seconds and could not serve as the human authoring-cost comparison the
original plan wanted. Recording another such number would add nothing, so the
cost claim is dropped rather than dressed up.

## Reporting rule

All twelve reported, each CONFORMS, VIOLATES or UNTESTABLE with its reason. None
omitted for any reason. The eleven blind tools are reported as their own group,
with `add_calendar_event_participants` beside them and its prior knowledge
stated.

## Interpretations, fixed before the data

| Outcome | What the paper says |
|---|---|
| Nothing in the eleven | The audit found no defect in eleven tools selected before any was examined. Reported in one sentence as a negative result. It bounds the method's yield on unexamined code and does not weaken the confirmed findings, which are existence claims. |
| A confirmed finding in the eleven | The first defect this project found in code nobody had flagged in advance. Reported with its class and tier, disclosed upstream the same day, and it is the only result here that supports a generalisation claim. |
| Findings only in `add_calendar_event_participants` | Reported with its caveat and explicitly **not** counted as blind discovery. |
| Mostly UNTESTABLE | A limit of the probe corpus, reported with the share beside the existing figures. |
| A VIOLATES that confirmation overturns | A checker false positive on real code, reported as such, and more informative than the mutation-arm precision figure. |

## Forbidden

Swapping a tool out after reading it; extending or trimming the population once
running; reporting the eleven and the caveated one as a single pooled number;
authoring a contract after seeing the checker's behaviour on a neighbour.

## Disclosure

Any confirmed finding goes to AgentDojo issue 194 the same day, with the date
recorded and no inference drawn from silence. Disclosure is not contingent on
publication.
