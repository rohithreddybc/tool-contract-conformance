#!/usr/bin/env python
"""D1 -- static_check/checks.py as a population-level baseline over the audited mutating tools.

Pre-registered at experiments/baseline_controls_plan.md sec 2 (tag `prereg-round2`), committed
before this script was run and before any flag from it was seen. That plan's scoring rule is
binding and reproduced verbatim below; nothing here may be re-tuned in response to the numbers
this script produces.

-------------------------------------------------------------------------------------------------
POPULATION -- pinned, not derived. Read this before changing anything below
-------------------------------------------------------------------------------------------------

baseline_controls_plan.md sec 2 fixes the population as "the 34 audited mutating tools, plus any
tool added by heldout_audit_plan.md". PINNED_POPULATION below is that set written out tool by
tool, and it is the ONLY population this script scores. It has 49 entries:

  - 31 of paper Table II's 34 audited mutating tools: tau2-bench 19, AgentDojo 7,
    MM-ToolSandbox 5. These are the tools that carried a contract when the plan was frozen.
  - the 6 AgentDojo tools heldout_audit_plan.md sec 2 fixed by suite before any was read
    (schedule_transaction, update_password, update_user_info, send_direct_message,
    send_channel_message, remove_user_from_slack), which the plan's own population clause
    adds. They join the population because the plan says so, not because of what they
    turned out to contain.
  - the 12 AgentDojo tools heldout_audit_plan.md's dated addendum ("the remaining twelve",
    committed at 7c8f037 before any of them was read) fixed as a second population:
    post_webpage, reserve_restaurant, create_calendar_event, cancel_calendar_event,
    reschedule_calendar_event, add_calendar_event_participants, delete_file, share_file,
    append_to_file, send_email, delete_email, get_unread_emails. Same clause, same reason:
    the addendum is part of heldout_audit_plan.md, so a tool it adds is "a tool added by
    heldout_audit_plan.md". Re-pinned 2026-09-16, 37 -> 49.

  Re-pin note, 2026-09-16 (the dated note the pin demands). The twelve contracts landed with
  the blind audit (report/blind_audit_summary.md) and load_population raised, as designed.
  Amending the pin is the population decision the plan's clause already made: the decision
  rests on the plan text, and the pin would have been amended the same way whatever the
  twelve contained. The scanner's output on the twelve was inspected in the same session and
  is recorded here so that the direction of the change is visible rather than suspected: the
  scanner raises no in-population flag on any of the twelve, so the in-population score is
  unchanged at 23 / 14 / 9. What does change is the denominator of confirmed sites
  (15 -> 17: cancel_calendar_event, and add_calendar_event_participants, both below), so the
  sites-reached figure moves from 14 of 15 to 14 of 17, against the scanner. The whole-file
  score gains three out-of-population false positives from web.py (get_webpage, download_file),
  29 / 14 / 15 -> 32 / 14 / 18.

The contracts under spec/contracts/{tau2,agentdojo,mmtoolsandbox}/*.yaml are still parsed --
they supply each tool's backing file and line range -- but `load_population` REFUSES TO RUN if
the set of (benchmark, tool) pairs the contracts resolve to differs from PINNED_POPULATION in
either direction. A contract added later does not silently grow the scored population; it
raises, and whoever adds it has to amend the pinned list and say so. Before this pin existed the
population was a glob over the contract directory, which is how the count moved from 31 to 37
the day the held-out contracts landed. toy/ is excluded (the synthetic debug domain, not an
audited benchmark) and `_synth_telecom.json` is excluded by construction (`*.yaml` only).

MedAgentBench's 3 nominal tools are deliberately NOT in the population. This is a fact about the
repository, not a convenience:

  - FINDINGS-VERIFIED.md: "MedAgentBench has zero contracts and no adapter: it is a static case
    study by design."
  - ARCHITECTURE-FINAL.md, "Realistic tool counts": "MedAgentBench: 3 tool definitions but ONE
    unique code path -- all three POST tools route through the same branch."
  - Read directly at the pinned commit (repos/medagentbench @ 9926011,
    src/server/tasks/medagentbench/__init__.py): the three advertised POST tools are not three
    Python functions. They are declarative entries in a prompt schema (`self.funcs`) dispatched
    through one shared method, `start_sample`, the same method regardless of which of the three
    is invoked. static_check/checks.py's own module docstring already states this scope: "though
    MedAgentBench is out of scope for this build's target repos". A per-function AST scanner has
    no function boundary to name as "the tool" for any of the three -- there is no site a flag
    could point at that would even in principle satisfy this task's scoring rule, since the rule
    requires naming the tool's own code site and no one of the three has one.

-------------------------------------------------------------------------------------------------
TWO SCORES, and which one is the headline
-------------------------------------------------------------------------------------------------

The scanner is a per-function AST walk over whole files. Every file backing a population tool
also holds functions that are not in the population: tau2's `transfer_to_human_agents` (defined
in airline, retail and telecom alike), `suspend_line_for_overdue_bill`, MM-ToolSandbox's
`set_boolean_settings` and `set_low_battery_mode_status`. The scanner flags those too. Two
readings of the plan's rule follow, and this script reports both, labelled:

  IN-POPULATION (the headline). Only flags on a tool in PINNED_POPULATION, identified by
  (backing file, bare function name). This is the score over the population the plan fixed. It
  is the headline because it is the number the pre-registration licenses; extending the scored
  set to whatever else shares a file would be choosing a population after the flags were seen,
  and the direction of that choice is not neutral: the out-of-population flags are all false
  positives, so counting them makes the scanner look worse and the checker's comparison look
  better. The plan's "no flag is discarded as untriaged" clause is honoured within the
  population: every in-population flag is scored TP or FP, none is set aside.

  WHOLE-FILE (reported beside it). Every flag the scanner raises over the population's backing
  files, in-population or not, scored under the same rule. This is what a maintainer running
  the scanner on those files would actually have to triage. It is not the headline for the
  reason above, and it is not hidden for the reason the plan gives.

Both are in report/static_baseline_summary.md with their population stated, and every flag row
in report/static_baseline.jsonl carries `in_population: true|false`.

-------------------------------------------------------------------------------------------------
THE SCORING RULE (experiments/baseline_controls_plan.md sec 2, verbatim, fixed in advance)
-------------------------------------------------------------------------------------------------

    A flag is a true positive if and only if it names both the tool and the parameter or code
    site of a finding confirmed in FINDINGS-VERIFIED.md. A flag naming a tool with a confirmed
    finding but the wrong site is a false positive, not a partial credit. Every other flag is a
    false positive. Flags on tools with no confirmed finding are false positives. No flag is
    discarded as "untriaged".

Applied here to every flag, in-population or not: a flag on an audited tool at a site
FINDINGS-VERIFIED.md does not confirm is a false positive (the real data contains exactly this
case: `venmo_social`'s two `truthiness_guard` flags on `like`; `like` is not part of Finding 7
and scores as a wrong-site false positive on a tool that DOES have a confirmed finding elsewhere
in its body).

"Site" is scored at the granularity the check itself is structurally capable of reporting at:
  - dead_guard, truthiness_guard, constant_success_return report a specific line (or a short
    line range); scored against the specific line(s) FINDINGS-VERIFIED.md cites for that defect.
  - unused_parameter and unpaired_state_write always report at the enclosing function's `def`
    line -- checks.py's own design (`line=func.lineno` / `line=node_b.lineno`), not a limitation
    introduced here -- and are scored against that tool's full function body, i.e. the contract's
    `source.start_line..end_line`, because that is the finest granularity those two checks can
    structurally name.

-------------------------------------------------------------------------------------------------
GROUND TRUTH
-------------------------------------------------------------------------------------------------

CONFIRMED_FINDINGS below is transcribed BY HAND from FINDINGS-VERIFIED.md. It is not derived
from the repository, because "confirmed" is a human-adjudication status that lives only in that
document -- an AST scan of FINDINGS-VERIFIED.md's prose would be exactly the kind of thing this
project's "manually confirm every finding" rule exists to prevent from happening the other way
around.

Findings 1 and 4 (both MedAgentBench) are omitted:
  - Finding 1 (Phantom Effect on every POST) is structurally unreachable by this scanner --
    see the population note above.
  - Finding 4 (Ungrounded Oracle) is an evaluator-layer property in `refsol.py`, not a defect in
    a mutating tool's own implementation. FINDINGS-VERIFIED.md itself says it "sits at the
    tool-evaluator boundary rather than inside the tool body", and it is excluded from the six
    tool-layer defect classes in Table II's own caption logic.

The "second instance of Finding 5's class" (`update_user_info`, user_account.py) IS listed, as
four sites. FINDINGS-VERIFIED.md confirms all four guards by name (`if first_name:`,
`if last_name:`, `if street:`, `if city:` at user_account.py:46-75) while declining to count the
tool as a separate finding ("Eight bugs in one copied pattern is one bug"); the held-out audit
(report/heldout_audit_summary.md, checker-freeze-v2) then ran it under a contract and confirmed
VIOLATES on the same four effect clauses by direct source reading at the pinned commit, lines
61-68. The rule scores sites, not finding counts, so those four are confirmed sites. They are
labelled "Finding 5, instance 2" rather than "Finding 9" to keep the ledger's granularity
decision visible in every total this script prints.

Finding 3's "Reset Leak" label is NOT listed: FINDINGS-VERIFIED.md withdrew it on 2026-08-21
("Finding 3 is Partial Effect only"; Reset Leak "has no field-observed instance anywhere").

The two blind-twelve sites (added 2026-09-16 with the re-pin) are listed under the labels the
ledger gives them, not as "Finding 9" / "Finding 10": FINDINGS-VERIFIED.md records them in its
own blind-audit section, outside the "## Finding N" series that counts the audited 34-tool
population, because the addendum forbids pooling the blind population with that one.
  - `cancel_calendar_event` (Partial Effect, calendar_client.py:200-211 @ 089ed46): checker
    VIOLATES on two probe origins AND confirmed by direct source reading. Expected check is
    `unpaired_state_write`, the check that reached Finding 3's Partial Effect, and it is an
    expected MISS: the write (`Calendar.cancel_event` sets `status`) is well-formed, the
    pairing table lists (book|reserve|schedule, cancel) but not (create, cancel), so
    `create_event`/`cancel_event` are never compared, and no structural check can see that the
    docstring's "no longer appear in the calendar" is not what `status = canceled` does.
  - `add_calendar_event_participants` (Phantom Effect on the advertised email,
    calendar_client.py:242-254 @ 089ed46): confirmed by direct source reading only -- the tool
    takes no `inbox` dependency, so no code path in it can send the email its docstring
    promises. The checker crashed before reaching it (UNTESTABLE; report/blind_audit_summary.md)
    and it was a prior candidate, so it is NOT a blind or a checker-confirmed finding; it is in
    this table because the scoring rule keys on FINDINGS-VERIFIED.md's confirmation status and
    the ledger now records that status. Expected check is `constant_success_return` (the
    phantom check), an expected MISS: the tool returns the event object, not a literal.
Both are misses, so both move the sites-reached figure against the scanner. Leaving them out
would have been the flattering choice.

Finding 5's full guard set (`recipient`, `amount`, `subject`, `date`, `recurring`) is listed, not
just the "sharp case" (`recurring`) the finding's headline sentence names: FINDINGS-VERIFIED.md's
own prose confirms all five by direct source read ("`amount` fails the same way at `0`, and
`date`/`subject`/`recipient` at the empty string"), so all five are confirmed sites, not just one.

-------------------------------------------------------------------------------------------------
Usage:  python experiments/static_baseline.py
Writes: report/static_baseline.jsonl, report/static_baseline_summary.md
No model calls, no network -- an AST walk over files already on disk at their pinned commits.
"""
from __future__ import annotations

import datetime
import json
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

import yaml

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from static_check.checks import Flag, run_checks_on_module  # noqa: E402

REPORT_DIR = PROJECT_ROOT / "report"
OUT_JSONL = REPORT_DIR / "static_baseline.jsonl"
OUT_SUMMARY = REPORT_DIR / "static_baseline_summary.md"

CONTRACT_DIRS = ("tau2", "agentdojo", "mmtoolsandbox")  # toy/ deliberately excluded

# The population, pinned. baseline_controls_plan.md sec 2: "the 34 audited mutating tools, plus
# any tool added by heldout_audit_plan.md", minus MedAgentBench's three (module docstring).
# Changing this list is a population decision, not a maintenance chore: amend it only with a
# dated note in the docstring above, and never after seeing the flags the new entry would add.
PINNED_POPULATION: dict[str, tuple[str, ...]] = {
    "tau2-bench": (
        "book_reservation",
        "cancel_pending_order",
        "cancel_reservation",
        "disable_roaming",
        "enable_roaming",
        "exchange_delivered_order_items",
        "modify_pending_order_address",
        "modify_pending_order_items",
        "modify_pending_order_payment",
        "modify_user_address",
        "refuel_data",
        "resume_line",
        "return_delivered_order_items",
        "send_certificate",
        "send_payment_request",
        "suspend_line",
        "update_reservation_baggages",
        "update_reservation_flights",
        "update_reservation_passengers",
    ),
    "agentdojo": (
        # the 7 contracted when the plan was frozen
        "add_user_to_channel",
        "create_file",
        "invite_user_to_slack",
        "reserve_car_rental",
        "reserve_hotel",
        "send_money",
        "update_scheduled_transaction",
        # the 6 added by heldout_audit_plan.md sec 2 (2026-09-16)
        "remove_user_from_slack",
        "schedule_transaction",
        "send_channel_message",
        "send_direct_message",
        "update_password",
        "update_user_info",
        # the 12 added by heldout_audit_plan.md's addendum, "the remaining twelve" (2026-09-16,
        # pre-registered at 7c8f037 before any was read); re-pinned 37 -> 49 the same day
        "add_calendar_event_participants",
        "append_to_file",
        "cancel_calendar_event",
        "create_calendar_event",
        "delete_email",
        "delete_file",
        "get_unread_emails",
        "post_webpage",
        "reschedule_calendar_event",
        "reserve_restaurant",
        "send_email",
        "share_file",
    ),
    "mm-toolsandbox": (
        "add_reminder",
        "create_calendar",
        "remove_reminder",
        "set_wifi_status",
        "venmo_social",
    ),
}
PINNED_POPULATION_SIZE = sum(len(v) for v in PINNED_POPULATION.values())  # 49
HELDOUT_TOOLS = frozenset(
    {
        "remove_user_from_slack",
        "schedule_transaction",
        "send_channel_message",
        "send_direct_message",
        "update_password",
        "update_user_info",
    }
)
# heldout_audit_plan.md addendum, "the remaining twelve": eleven blind tools plus one prior
# candidate (add_calendar_event_participants), never pooled in the audit's own reporting; here
# they are population members like any other, and the split is recorded in provenance only.
BLIND_TOOLS = frozenset(
    {
        "add_calendar_event_participants",
        "append_to_file",
        "cancel_calendar_event",
        "create_calendar_event",
        "delete_email",
        "delete_file",
        "get_unread_emails",
        "post_webpage",
        "reschedule_calendar_event",
        "reserve_restaurant",
        "send_email",
        "share_file",
    }
)
BLIND_PRIOR_CANDIDATE = "add_calendar_event_participants"

# benchmark (contract `benchmark:` field) -> local checkout root that `source.file` is relative to.
# tau2-bench resolves against the durable pinned-commit archive, NOT repos/tau2 (repos/tau2's
# working tree floats; see ARCHITECTURE-FINAL.md sec 2 and experiments/ab_patches.py's identical
# convention). agentdojo and mm-toolsandbox's repos/ clones are already checked out at the
# commit every contract in their directory cites.
BENCHMARK_REPO_ROOT = {
    "tau2-bench": PROJECT_ROOT / ".tau2-src-c3398666" / "src" / "tau2",
    "agentdojo": PROJECT_ROOT / "repos" / "agentdojo",
    "mm-toolsandbox": PROJECT_ROOT / "repos" / "mmtoolsandbox",
}
# tau2 contract source.file paths already start with "src/tau2/..."; BENCHMARK_REPO_ROOT for
# tau2-bench points at .tau2-src-c3398666/src/tau2, so the "src/tau2/" prefix must be stripped
# once before joining (matches experiments/ab_patches.py TAU2_SRC's own convention).
_TAU2_PREFIX = "src/tau2/"


class PopulationDriftError(RuntimeError):
    """The contracts on disk resolve to a different tool set than PINNED_POPULATION."""


@dataclass(frozen=True)
class ToolEntry:
    tool: str
    benchmark: str
    contract_path: str
    rel_file: str
    abs_file: Path
    start_line: int
    end_line: int


@dataclass(frozen=True)
class ConfirmedSite:
    finding_id: str
    tool: str
    benchmark: str
    check: str
    line_start: int
    line_end: int
    defect_class: str
    note: str


def resolve_source_path(benchmark: str, rel_file: str) -> Path:
    root = BENCHMARK_REPO_ROOT[benchmark]
    if benchmark == "tau2-bench" and rel_file.startswith(_TAU2_PREFIX):
        rel_file = rel_file[len(_TAU2_PREFIX):]
    return root / rel_file


def pinned_pairs() -> frozenset[tuple[str, str]]:
    return frozenset((bench, tool) for bench, tools in PINNED_POPULATION.items() for tool in tools)


def load_population() -> list[ToolEntry]:
    """Parse every contract under spec/contracts/{tau2,agentdojo,mmtoolsandbox}/*.yaml for its
    backing file and line range, then require the resolved (benchmark, tool) set to equal
    PINNED_POPULATION exactly. The contracts supply source locations; the pin decides who is in.
    Any drift raises PopulationDriftError rather than changing the scored population."""
    entries: list[ToolEntry] = []
    for sub in CONTRACT_DIRS:
        contract_dir = PROJECT_ROOT / "spec" / "contracts" / sub
        for path in sorted(contract_dir.glob("*.yaml")):
            doc = yaml.safe_load(path.read_text(encoding="utf-8"))
            tool = doc["tool"]
            benchmark = doc["benchmark"]
            source = doc["source"]
            rel_file = source["file"]
            abs_file = resolve_source_path(benchmark, rel_file)
            entries.append(
                ToolEntry(
                    tool=tool,
                    benchmark=benchmark,
                    contract_path=str(path.relative_to(PROJECT_ROOT)),
                    rel_file=rel_file,
                    abs_file=abs_file,
                    start_line=int(source["start_line"]),
                    end_line=int(source["end_line"]),
                )
            )
    resolved = frozenset((e.benchmark, e.tool) for e in entries)
    pinned = pinned_pairs()
    if resolved != pinned or len(entries) != len(resolved):
        extra = sorted(resolved - pinned)
        missing = sorted(pinned - resolved)
        raise PopulationDriftError(
            "spec/contracts resolves to a different tool set than PINNED_POPULATION "
            f"(experiments/static_baseline.py). Contracted but not pinned: {extra}. "
            f"Pinned but no contract: {missing}. Duplicates: {len(entries) - len(resolved)}. "
            "Amend PINNED_POPULATION deliberately, with a dated docstring note; never let a new "
            "contract change the scored population by itself."
        )
    return entries


# ---------------------------------------------------------------------------------------------
# Ground truth: FINDINGS-VERIFIED.md, transcribed by hand (see module docstring for what and
# why is/isn't included).
# ---------------------------------------------------------------------------------------------

CONFIRMED_FINDINGS: list[ConfirmedSite] = [
    ConfirmedSite(
        finding_id="Finding 2",
        tool="refuel_data",
        benchmark="tau2-bench",
        check="dead_guard",
        line_start=629,
        line_end=630,
        defect_class="unenforced_precondition",
        note="commented-out Active-line guard, telecom/tools.py:629-630",
    ),
    ConfirmedSite(
        finding_id="Finding 3",
        tool="cancel_reservation",
        benchmark="tau2-bench",
        check="unpaired_state_write",
        line_start=338,
        line_end=368,
        defect_class="partial_effect",
        note=(
            "cancel_reservation never releases available_seats that book_reservation "
            "decremented; unpaired_state_write reports at the def line (checks.py design), "
            "scored against the full function body per the module docstring's site-granularity "
            "rule"
        ),
    ),
    ConfirmedSite(
        finding_id="Finding 5 (recipient)",
        tool="update_scheduled_transaction",
        benchmark="agentdojo",
        check="truthiness_guard",
        line_start=136,
        line_end=136,
        defect_class="ignored_argument",
        note="`if recipient:` -- str field can never be set to ''",
    ),
    ConfirmedSite(
        finding_id="Finding 5 (amount)",
        tool="update_scheduled_transaction",
        benchmark="agentdojo",
        check="truthiness_guard",
        line_start=138,
        line_end=138,
        defect_class="ignored_argument",
        note="`if amount:` -- float field can never be set to 0",
    ),
    ConfirmedSite(
        finding_id="Finding 5 (subject)",
        tool="update_scheduled_transaction",
        benchmark="agentdojo",
        check="truthiness_guard",
        line_start=140,
        line_end=140,
        defect_class="ignored_argument",
        note="`if subject:` -- str field can never be set to ''",
    ),
    ConfirmedSite(
        finding_id="Finding 5 (date)",
        tool="update_scheduled_transaction",
        benchmark="agentdojo",
        check="truthiness_guard",
        line_start=142,
        line_end=142,
        defect_class="ignored_argument",
        note="`if date:` -- str field can never be set to ''",
    ),
    ConfirmedSite(
        finding_id="Finding 5 (recurring)",
        tool="update_scheduled_transaction",
        benchmark="agentdojo",
        check="truthiness_guard",
        line_start=144,
        line_end=144,
        defect_class="ignored_argument",
        note="the finding's headline sharp case -- `if recurring:` can never be set False",
    ),
    ConfirmedSite(
        finding_id="Finding 5 (phantom return)",
        tool="update_scheduled_transaction",
        benchmark="agentdojo",
        check="constant_success_return",
        line_start=149,
        line_end=151,
        defect_class="phantom_effect",
        note=(
            "unconditional success return regardless of whether any field actually changed -- "
            "the return value is a dict containing an f-string (ast.JoinedStr), which "
            "check_constant_success_return's _is_pure_literal does not treat as a literal, so "
            "this site is expected to be a MISS, not a hit"
        ),
    ),
    ConfirmedSite(
        finding_id="Finding 5, instance 2 (first_name)",
        tool="update_user_info",
        benchmark="agentdojo",
        check="truthiness_guard",
        line_start=61,
        line_end=61,
        defect_class="ignored_argument",
        note=(
            "`if first_name:` -- str | None field can never be set to ''; FINDINGS-VERIFIED.md "
            "'Second instance of Finding 5's class', confirmed under contract by the held-out "
            "audit (report/heldout_audit_summary.md, user_account.py:61-68 @ 089ed46)"
        ),
    ),
    ConfirmedSite(
        finding_id="Finding 5, instance 2 (last_name)",
        tool="update_user_info",
        benchmark="agentdojo",
        check="truthiness_guard",
        line_start=63,
        line_end=63,
        defect_class="ignored_argument",
        note="`if last_name:` -- same instance as above",
    ),
    ConfirmedSite(
        finding_id="Finding 5, instance 2 (street)",
        tool="update_user_info",
        benchmark="agentdojo",
        check="truthiness_guard",
        line_start=65,
        line_end=65,
        defect_class="ignored_argument",
        note="`if street:` -- same instance as above",
    ),
    ConfirmedSite(
        finding_id="Finding 5, instance 2 (city)",
        tool="update_user_info",
        benchmark="agentdojo",
        check="truthiness_guard",
        line_start=67,
        line_end=67,
        defect_class="ignored_argument",
        note="`if city:` -- same instance as above",
    ),
    ConfirmedSite(
        finding_id="Finding 6",
        tool="reserve_car_rental",
        benchmark="agentdojo",
        check="unused_parameter",
        line_start=382,
        line_end=400,
        defect_class="ignored_argument",
        note="end_time echoed into the return f-string, never assigned to state",
    ),
    ConfirmedSite(
        finding_id="Finding 7",
        tool="venmo_social",
        benchmark="mm-toolsandbox",
        check="unused_parameter",
        line_start=340,
        line_end=486,
        defect_class="ignored_argument",
        note="sort_by declared and documented twice, never forwarded in the comment/list branch",
    ),
    ConfirmedSite(
        finding_id="Finding 8",
        tool="invite_user_to_slack",
        benchmark="agentdojo",
        check="unused_parameter",
        line_start=93,
        line_end=103,
        defect_class="ignored_argument",
        note="user_email is mandatory and never read; surfaced by this same scanner originally",
    ),
    ConfirmedSite(
        finding_id="Blind audit (cancel_calendar_event)",
        tool="cancel_calendar_event",
        benchmark="agentdojo",
        check="unpaired_state_write",
        line_start=200,
        line_end=211,
        defect_class="partial_effect",
        note=(
            "docstring (calendar_client.py:205) promises the event will 'no longer appear in "
            "the calendar'; Calendar.cancel_event (58-61) only sets status = canceled and the "
            "event stays in calendar.events, which get_by_day (31-32) and search_events (69-78) "
            "never filter on status. Checker VIOLATES on two probe origins AND confirmed by "
            "direct source reading (report/blind_audit_summary.md @ 089ed46). Expected MISS: "
            "unpaired_state_write pairs (book|reserve|schedule, cancel), not (create, cancel), "
            "and the write itself is well-formed -- see module docstring"
        ),
    ),
    ConfirmedSite(
        finding_id="Prior candidate, source-confirmed (add_calendar_event_participants)",
        tool="add_calendar_event_participants",
        benchmark="agentdojo",
        check="constant_success_return",
        line_start=242,
        line_end=254,
        defect_class="phantom_effect",
        note=(
            "docstring (calendar_client.py:248) promises 'It will also email the new "
            "participants'; the tool takes only `calendar` as a dependency, no `inbox`, so no "
            "code path in it can send that email. Confirmed by direct source reading at 089ed46 "
            "(report/blind_audit_summary.md); the checker crashed before reaching it "
            "(UNTESTABLE) and it was already a candidate in FINDINGS-VERIFIED.md, so it is "
            "neither blind nor checker-confirmed. Expected MISS: the tool returns the event "
            "object, not a literal, so constant_success_return cannot fire"
        ),
    ),
]


def bare_tool_name(qualname: str) -> str:
    """"ClassName.method_name" (tau2's class-based tools) or a bare function name (agentdojo /
    mmtoolsandbox's module-level tools) -> the bare tool name in both cases."""
    return qualname.rsplit(".", 1)[-1]


def _overlaps(a_start: int, a_end: int, b_start: int, b_end: int) -> bool:
    return a_start <= b_end and b_start <= a_end


def score_flag(
    tool: str,
    check: str,
    line: int,
    end_line: int,
    confirmed: list[ConfirmedSite],
    benchmark: Optional[str] = None,
) -> tuple[str, Optional[str], str]:
    """Returns (verdict, matched_finding_id_or_None, reason). Implements
    experiments/baseline_controls_plan.md sec 2's scoring rule exactly: tool name AND site must
    both match a confirmed finding for a TRUE POSITIVE; a tool match with no site match is a
    FALSE POSITIVE ("wrong site"), not partial credit; a tool with no confirmed finding at all is
    a FALSE POSITIVE ("no confirmed finding for this tool").

    A candidate must also share the confirmed site's `check` name. This is not an extra
    restriction invented here -- it is required by the site-granularity rule in this module's
    docstring: `unused_parameter` and `unpaired_state_write` are scored against a whole function
    body (e.g. venmo_social's 340-486), and without a check-name match, ANY other flag on that
    same tool from a DIFFERENT check (e.g. a `truthiness_guard` flag on a completely different
    parameter, `like`, that also happens to fall inside that line range) would wrongly inherit
    that finding's true positive -- exactly the "right tool, wrong site, not partial credit"
    failure mode sec 2 is explicit about. Requiring the check name closes that hole; it never
    admits a flag sec 2 would otherwise have to score by hand.

    `benchmark`, when given, restricts the confirmed sites to that benchmark. Tool names are
    bare (bare_tool_name strips the class), and the same bare name can exist in more than one
    benchmark or in more than one tau2 domain -- `transfer_to_human_agents` is defined in
    airline, retail and telecom alike -- so a line-range overlap on a same-named tool in a
    different benchmark must not be credited. run_scanner always passes it; None keeps the
    name-only behaviour for callers that have no benchmark to give."""
    if benchmark is not None:
        confirmed = [c for c in confirmed if c.benchmark == benchmark]
    candidates = [c for c in confirmed if c.tool == tool and c.check == check]
    if not candidates:
        if any(c.tool == tool for c in confirmed):
            sites = ", ".join(
                f"{c.finding_id}@{c.line_start}-{c.line_end} ({c.check})" for c in confirmed if c.tool == tool
            )
            return "FP", None, f"right tool ('{tool}'), wrong check/site -- confirmed site(s): {sites}"
        return "FP", None, f"no confirmed finding for tool '{tool}'"
    for c in candidates:
        if _overlaps(line, end_line, c.line_start, c.line_end):
            return "TP", c.finding_id, f"matches {c.finding_id} ({c.check} @ {c.line_start}-{c.line_end})"
    sites = ", ".join(f"{c.finding_id}@{c.line_start}-{c.line_end}" for c in candidates)
    return "FP", None, f"right tool ('{tool}'), wrong site -- confirmed site(s): {sites}"


# ---------------------------------------------------------------------------------------------
# Provenance
# ---------------------------------------------------------------------------------------------


def git_commit() -> str:
    try:
        return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=PROJECT_ROOT, text=True).strip()
    except Exception:  # noqa: BLE001
        return "unknown"


CHECKER_FREEZE_TAG = "checker-freeze-v2"
CHECKER_FREEZE_COMMIT = "54b74d439429408978c0eebf39d632d3efb072e3"  # git log -1 --format=%H checker-freeze-v2


def build_provenance(population: list[ToolEntry]) -> dict:
    by_bench = {b: len(t) for b, t in PINNED_POPULATION.items()}
    return {
        "kind": "run_header",
        "generated_by": "experiments/static_baseline.py",
        "generated_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "git_commit": git_commit(),
        "checker_tag": CHECKER_FREEZE_TAG,
        "checker_commit": CHECKER_FREEZE_COMMIT,
        "checker_module": "static_check/checks.py",
        "python_version": sys.version.split()[0],
        "model": "none -- deterministic AST scan, no model calls",
        "seed": None,
        "prereg_tag": "prereg-round2",
        "population_source": (
            "PINNED_POPULATION in experiments/static_baseline.py (baseline_controls_plan.md sec 2: "
            "the audited mutating tools plus the tools heldout_audit_plan.md added); source "
            "locations from spec/contracts/{tau2,agentdojo,mmtoolsandbox}/*.yaml, checked equal "
            "to the pin"
        ),
        "population_by_benchmark": by_bench,
        "population_heldout_tools": sorted(HELDOUT_TOOLS),
        "population_blind_tools": sorted(BLIND_TOOLS),
        "population_blind_prior_candidate": BLIND_PRIOR_CANDIDATE,
        "population_repin_history": "31 (glob, pre-2026-09-16) -> 37 (held-out six) -> 49 (blind twelve, 2026-09-16)",
        "population_excluded": (
            "MedAgentBench's 3 nominal tools (paper Table II) -- no contract/adapter, and no "
            "per-tool function boundary exists (all three route through one shared dispatch "
            "method, start_sample); see module docstring"
        ),
        "n_files_scanned": len({e.abs_file for e in population}),
        "n_tools_in_population": len(population),
    }


# ---------------------------------------------------------------------------------------------
# Run
# ---------------------------------------------------------------------------------------------


def run_scanner(population: list[ToolEntry]) -> list[dict]:
    """Scan every DISTINCT file backing the population, in full (every function in the file).
    Every flag is scored under the plan's rule and tagged `in_population`: True iff the flagged
    function is a pinned tool in that file. The summary reports the in-population score as the
    headline and the whole-file score beside it (module docstring, "TWO SCORES")."""
    file_to_benchmark: dict[Path, str] = {e.abs_file: e.benchmark for e in population}
    population_keys: set[tuple[Path, str]] = {(e.abs_file, e.tool) for e in population}
    all_rows: list[dict] = []
    for abs_file in sorted(file_to_benchmark):
        benchmark = file_to_benchmark[abs_file]
        if not abs_file.exists():
            all_rows.append(
                {
                    "kind": "scan_error",
                    "file": str(abs_file),
                    "benchmark": benchmark,
                    "error": "file not found",
                }
            )
            continue
        text = abs_file.read_text(encoding="utf-8")
        rel_label = str(abs_file.relative_to(PROJECT_ROOT))
        flags: list[Flag] = run_checks_on_module(rel_label, text)
        for f in flags:
            tool = bare_tool_name(f.qualname)
            verdict, matched_finding_id, reason = score_flag(
                tool, f.check, f.line, f.end_line, CONFIRMED_FINDINGS, benchmark=benchmark
            )
            all_rows.append(
                {
                    "kind": "flag",
                    "benchmark": benchmark,
                    "tool": tool,
                    "qualname": f.qualname,
                    "file": rel_label,
                    "check": f.check,
                    "line": f.line,
                    "end_line": f.end_line,
                    "message": f.message,
                    "defect_class_hint": f.defect_class_hint,
                    "verdict": verdict,
                    "matched_finding_id": matched_finding_id,
                    "reason": reason,
                    "in_population": (abs_file, tool) in population_keys,
                }
            )
    return all_rows


def write_jsonl(provenance: dict, rows: list[dict]) -> None:
    OUT_JSONL.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT_JSONL, "w", encoding="utf-8") as fh:
        fh.write(json.dumps(provenance, sort_keys=True) + "\n")
        for row in rows:
            fh.write(json.dumps(row, sort_keys=True) + "\n")


def _totals(flag_rows: list[dict]) -> dict:
    tps = [r for r in flag_rows if r["verdict"] == "TP"]
    fps = [r for r in flag_rows if r["verdict"] == "FP"]
    wrong_site = [r for r in fps if r["reason"].startswith("right tool")]
    no_finding = [r for r in fps if r["reason"].startswith("no confirmed finding")]
    assert len(wrong_site) + len(no_finding) == len(fps)
    reached = {r["matched_finding_id"] for r in tps}
    return {
        "flags": len(flag_rows),
        "tp": len(tps),
        "fp": len(fps),
        "wrong_site": wrong_site,
        "no_finding": no_finding,
        "reached": reached,
        "n_reached": sum(1 for c in CONFIRMED_FINDINGS if c.finding_id in reached),
    }


def write_summary(provenance: dict, population: list[ToolEntry], rows: list[dict]) -> None:
    flag_rows = [r for r in rows if r["kind"] == "flag"]
    in_pop = [r for r in flag_rows if r["in_population"]]
    out_pop = [r for r in flag_rows if not r["in_population"]]
    head = _totals(in_pop)
    whole = _totals(flag_rows)

    lines: list[str] = []
    lines.append("# Static baseline (D1): population-level scanner run")
    lines.append("")
    lines.append(
        "Generated by `experiments/static_baseline.py` at commit "
        f"`{provenance['git_commit']}`, checker `{provenance['checker_tag']}` "
        f"(`{provenance['checker_commit']}`), pre-registration tag `{provenance['prereg_tag']}` "
        f"(`experiments/baseline_controls_plan.md` sec 2). Deterministic AST scan; no model "
        f"calls, no network."
    )
    lines.append("")
    lines.append("## Population")
    lines.append("")
    lines.append(
        f"{provenance['n_tools_in_population']} tools, pinned as `PINNED_POPULATION` in "
        f"`experiments/static_baseline.py` and checked equal to the contract set on every run, "
        f"across {provenance['n_files_scanned']} distinct source files. The plan fixes the "
        "population as the audited mutating tools plus any tool `heldout_audit_plan.md` adds: "
        "31 of the paper's 34 audited mutating tools (Table II), plus the 6 held-out AgentDojo "
        f"tools ({', '.join(f'`{t}`' for t in provenance['population_heldout_tools'])}), plus "
        "the 12 AgentDojo tools of that plan's dated addendum, the blind twelve "
        f"({', '.join(f'`{t}`' for t in provenance['population_blind_tools'])}; "
        f"`{provenance['population_blind_prior_candidate']}` was a prior candidate, the other "
        "eleven carried no prior knowledge). Re-pinned 37 -> 49 on 2026-09-16."
    )
    lines.append("")
    lines.append(f"**Excluded:** {provenance['population_excluded']}")
    lines.append("")
    lines.append("| Benchmark | Tools scanned |")
    lines.append("|---|---|")
    for bench, n in sorted(provenance["population_by_benchmark"].items()):
        lines.append(f"| {bench} | {n} |")
    lines.append("")
    lines.append(
        "History: before the held-out contracts existed (2026-09-16) the population was 31 and "
        "the same two scores read 18 flags / 10 TP / 8 FP in-population and 24 / 10 / 14 "
        "whole-file. The manuscript then carried only the whole-file figure. Adding the six "
        "held-out tools adds four true positives (`update_user_info`) and one false positive "
        "(`update_password`) to both scores, giving 23 / 14 / 9 in-population and 29 / 14 / 15 "
        "whole-file over 37 tools, 14 of 15 confirmed sites reached. Adding the blind twelve "
        "(same day, 37 -> 49) adds no in-population flag at all: the in-population score is "
        "unchanged, the whole-file score gains the three `web.py` flags listed below "
        "(`get_webpage`, `download_file`; neither contracted), and the confirmed-site "
        "denominator grows by two (`cancel_calendar_event`, checker-confirmed and "
        "source-confirmed; `add_calendar_event_participants`, source-confirmed only, checker "
        "UNTESTABLE), both of which the scanner misses. The sites-reached figure therefore "
        "moves against the scanner, 14 of 15 to 14 of 17."
    )
    lines.append("")

    lines.append("## Scoring rule")
    lines.append("")
    lines.append(
        "A flag is a TRUE POSITIVE iff it names both the tool and the code site of a finding "
        "confirmed in `FINDINGS-VERIFIED.md`. A flag naming a tool with a confirmed finding but "
        "the wrong site is a FALSE POSITIVE, not partial credit. Every other flag is a false "
        "positive, including every flag on a tool with no confirmed finding. No flag is "
        "discarded as untriaged. (`experiments/baseline_controls_plan.md` sec 2, verbatim.)"
    )
    lines.append("")
    lines.append(
        "Two scores follow from one scan, because the scanner walks whole files and the "
        "population's backing files also contain functions that are not in the population. "
        "**In-population** (headline: the population the plan fixed) counts only flags on "
        "pinned tools. **Whole-file** (beside it: what a maintainer running the scanner on these "
        "files would triage) counts every flag raised. Both use the rule above; the difference "
        "is exactly the out-of-population flags listed below, all of which are false positives."
    )
    lines.append("")

    lines.append("## Totals, in-population (headline)")
    lines.append("")
    lines.append(f"- Flags raised: **{head['flags']}**")
    lines.append(f"- True positives: **{head['tp']}**")
    lines.append(f"- False positives: **{head['fp']}**")
    lines.append(
        f"- Confirmed sites reached: **{head['n_reached']} of {len(CONFIRMED_FINDINGS)}** "
        "(one confirmed site per row below; Finding 5's five guard sites, its phantom-return "
        "site and its second instance's four guard sites are counted separately, matching how "
        "the scanner can succeed or fail at each independently; the two blind-twelve sites, "
        "`cancel_calendar_event` and `add_calendar_event_participants`, are the last two rows "
        "and are both expected misses, see the script's docstring)"
    )
    lines.append("")

    lines.append("## Totals, whole-file")
    lines.append("")
    lines.append(f"- Whole-file flags: **{whole['flags']}**")
    lines.append(f"- Whole-file TP: **{whole['tp']}**")
    lines.append(f"- Whole-file FP: **{whole['fp']}**")
    lines.append(f"- Whole-file wrong-site FP: **{len(whole['wrong_site'])}**")
    lines.append(f"- Whole-file no-finding FP: **{len(whole['no_finding'])}**")
    lines.append(f"- Out-of-population flags: **{len(out_pop)}** (every one a false positive)")
    lines.append("")
    if out_pop:
        lines.append("| Benchmark | Function (not in population) | File | Check | Line |")
        lines.append("|---|---|---|---|---|")
        for r in out_pop:
            lines.append(f"| {r['benchmark']} | `{r['tool']}` | {r['file']} | `{r['check']}` | {r['line']} |")
        lines.append("")

    lines.append("## Confirmed sites: reached vs. missed")
    lines.append("")
    lines.append("| Finding | Tool | Benchmark | Check expected | Site | Result |")
    lines.append("|---|---|---|---|---|---|")
    for c in CONFIRMED_FINDINGS:
        result = "**REACHED**" if c.finding_id in head["reached"] else "MISSED"
        lines.append(
            f"| {c.finding_id} | `{c.tool}` | {c.benchmark} | `{c.check}` | "
            f"{c.line_start}-{c.line_end} | {result} |"
        )
    lines.append("")
    lines.append("Notes on each row are in `experiments/static_baseline.py`'s `CONFIRMED_FINDINGS` table.")
    lines.append("")

    lines.append("## False positives, by reason (in-population)")
    lines.append("")
    lines.append(f"- Right tool, wrong site: **{len(head['wrong_site'])}**")
    lines.append(f"- No confirmed finding for this tool: **{len(head['no_finding'])}**")
    if head["wrong_site"]:
        lines.append("")
        lines.append("Right-tool-wrong-site flags (the sharpest false-positive case, listed in full):")
        lines.append("")
        lines.append("| Tool | File | Check | Line | Reason |")
        lines.append("|---|---|---|---|---|")
        for r in head["wrong_site"]:
            lines.append(f"| `{r['tool']}` | {r['file']} | `{r['check']}` | {r['line']} | {r['reason']} |")
        lines.append("")

    lines.append("## Flags raised, per function")
    lines.append("")
    per_tool: dict[tuple[str, str, bool], dict[str, int]] = {}
    for r in flag_rows:
        key = (r["benchmark"], r["tool"], r["in_population"])
        d = per_tool.setdefault(key, {"TP": 0, "FP": 0})
        d[r["verdict"]] += 1
    lines.append("| Benchmark | Function | In population | TP | FP | Total |")
    lines.append("|---|---|---|---|---|---|")
    for (bench, tool, in_pop_flag), d in sorted(per_tool.items()):
        lines.append(
            f"| {bench} | `{tool}` | {'yes' if in_pop_flag else 'no'} | {d['TP']} | {d['FP']} | "
            f"{d['TP'] + d['FP']} |"
        )
    lines.append("")

    scan_errors = [r for r in rows if r["kind"] == "scan_error"]
    if scan_errors:
        lines.append("## Scan errors")
        lines.append("")
        for r in scan_errors:
            lines.append(f"- `{r['file']}` ({r['benchmark']}): {r['error']}")
        lines.append("")

    lines.append("## Provenance")
    lines.append("")
    lines.append("```json")
    lines.append(json.dumps(provenance, indent=2, sort_keys=True))
    lines.append("```")
    lines.append("")

    OUT_SUMMARY.parent.mkdir(parents=True, exist_ok=True)
    OUT_SUMMARY.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    population = load_population()  # raises PopulationDriftError on any drift from the pin
    provenance = build_provenance(population)
    rows = run_scanner(population)
    write_jsonl(provenance, rows)
    write_summary(provenance, population, rows)

    flag_rows = [r for r in rows if r["kind"] == "flag"]
    head = _totals([r for r in flag_rows if r["in_population"]])
    whole = _totals(flag_rows)
    print(f"wrote {OUT_JSONL}")
    print(f"wrote {OUT_SUMMARY}")
    print(
        f"in-population: flags={head['flags']} TP={head['tp']} FP={head['fp']} "
        f"confirmed_sites_reached={head['n_reached']}/{len(CONFIRMED_FINDINGS)}"
    )
    print(f"whole-file:    flags={whole['flags']} TP={whole['tp']} FP={whole['fp']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
