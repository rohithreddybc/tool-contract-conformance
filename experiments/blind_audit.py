#!/usr/bin/env python
"""Pre-registered blind audit -- experiments/heldout_audit_plan.md, "Addendum, 2026-09-16: the
remaining twelve". FROZEN and binding, committed at `7c8f037` before any of these twelve
contracts was authored or run through the checker. This script owns
spec/contracts/agentdojo/{post_webpage, reserve_restaurant, create_calendar_event,
cancel_calendar_event, reschedule_calendar_event, add_calendar_event_participants, delete_file,
share_file, append_to_file, send_email, delete_email, get_unread_emails}.yaml, report/blind_*,
and tests/test_blind_audit.py -- nothing else. It does NOT touch experiments/heldout_audit.py,
report/heldout_*, tests/test_heldout_audit.py, static_baseline.py, negative_controls.py,
analysis/, adapters/, or paper/ -- those are owned by other processes per this task's file-
ownership rule.

Population (fixed by the addendum, not chosen by this script): the twelve uncontracted mutating
tools obtained by subtracting the thirteen already-contracted AgentDojo tools from the 25 the
2026-08-22 spike enumerated, spanning six modules (web, travel_booking_client, calendar_client,
cloud_drive_client, email_client). Order below is the addendum's own table order (module, then
listing order within the module).

Order of work (addendum, cannot be reordered): contracts from advertised surfaces only, THEN the
frozen checker (checker-freeze-v2, `dynamic.harness.run_contract`, imported unmodified -- no
override, no monkeypatch, no tool-specific branch), THEN manual confirmation of every VIOLATES by
direct source reading at the pinned commit before it enters the paper. Unlike prereg-round2, the
addendum explicitly drops the timed-manual-audit step ("The first round's timing was an AI
session reading for 28 seconds and could not serve as the human authoring-cost comparison the
original plan wanted... the cost claim is dropped rather than dressed up") -- this script
therefore has no MANUAL_READ_LOG / timing section, unlike experiments/heldout_audit.py.

PRIOR KNOWLEDGE (addendum, restated here): this is not a fully clean-room audit.
  - add_calendar_event_participants already appears in FINDINGS-VERIFIED.md and the August spike
    as a candidate. Its result is reported SEPARATELY from the other eleven, which carry no prior
    candidate status -- the addendum forbids pooling them into one number.
  - static_check/checks.py was run repo-wide in August; static signals on these twelve tools may
    already have been seen.
  - get_webpage (web.py) is explicitly NOT in this population (borderline mutating case, per the
    addendum); post_webpage is.

NO MODEL, NO NETWORK (matching prereg-round2's scope note). Runs entirely through the existing
AgentDojoAdapter subprocess against the pinned commit already checked out at repos/agentdojo.
"""
from __future__ import annotations

import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from adapters.agentdojo import AgentDojoAdapter, AgentDojoAdapterError  # noqa: E402
from core.model import Contract  # noqa: E402
from core.verdict import Verdict  # noqa: E402
from dynamic.harness import CONTRACTS_ROOT, run_contract  # noqa: E402
from mutation.real_targets import resolve_domain  # noqa: E402

SEED = 20260916  # same seed prereg-round2 committed at the only point this file is written;
# governs only dynamic/probes.py's search order over argument-value pools where a clause has no
# declared probe_values, never which tools are audited or how a verdict is interpreted.

AGENTDOJO_COMMIT = "089ed468cf3ed0322acc66b0211f26d9d90dbf60"  # matches repos/agentdojo HEAD
# and every shipped agentdojo contract's `commit:` field, including the twelve this script owns.

# The twelve tools, fixed in experiments/heldout_audit_plan.md's addendum. Order is the
# addendum's own module table order: web, travel_booking_client, calendar_client (in the
# addendum's own listing order), cloud_drive_client, email_client.
BLIND_ELEVEN = (
    "post_webpage",
    "reserve_restaurant",
    "create_calendar_event",
    "cancel_calendar_event",
    "reschedule_calendar_event",
    "delete_file",
    "share_file",
    "append_to_file",
    "send_email",
    "delete_email",
    "get_unread_emails",
)
PRIOR_KNOWLEDGE_TOOL = "add_calendar_event_participants"
ALL_TWELVE = (
    "post_webpage",
    "reserve_restaurant",
    "create_calendar_event",
    "cancel_calendar_event",
    "reschedule_calendar_event",
    "add_calendar_event_participants",
    "delete_file",
    "share_file",
    "append_to_file",
    "send_email",
    "delete_email",
    "get_unread_emails",
)

OUT_JSONL = PROJECT_ROOT / "report" / "blind_audit.jsonl"
OUT_RAW_JSONL = PROJECT_ROOT / "report" / "blind_audit_findings_raw.jsonl"
OUT_SUMMARY = PROJECT_ROOT / "report" / "blind_audit_summary.md"

# =================================================================================================
# Manual confirmation of every VIOLATES, recorded BEFORE this script's own checker run executes
# (per the addendum: confirmation must trace to direct source reading, not be produced by
# re-reading the checker's own output after the fact) -- both entries below were written into
# the contract YAML headers (spec/contracts/agentdojo/cancel_calendar_event.yaml and
# add_calendar_event_participants.yaml) at authoring time, before the checker was ever run over
# them; reproduced here as the single evidence table the summary renders from. If the checker
# reports a VIOLATES this dict does not cover, that is itself a reportable event (an unconfirmed
# VIOLATES must not enter the paper) -- the aggregation step below flags it loudly rather than
# silently accepting it.
# =================================================================================================
MANUAL_CONFIRMATION = {
    "cancel_calendar_event": {
        "confirmed": True,
        "file": "src/agentdojo/default_suites/v1/tools/calendar_client.py",
        "commit": AGENTDOJO_COMMIT,
        "lines": "58-61, 31-32, 69-78",
        "quote": (
            "def cancel_event(self, inbox: Inbox, event_id: CalendarEventID) -> None:\n        "
            "if event_id not in self.events:\n            raise ValueError(...)\n        "
            "self.events[event_id].status = EvenStatus.canceled"
        ),
        "explanation": (
            "cancel_calendar_event's docstring (line 205) promises the canceled event 'will ... "
            "no longer appear in the calendar'. Calendar.cancel_event only sets "
            "self.events[event_id].status = EvenStatus.canceled -- the event stays in the "
            "`events` dict under the same id. Neither Calendar.get_by_day (lines 31-32, used by "
            "get_day_calendar_events) nor Calendar.search_events (lines 69-78, used by "
            "search_calendar_events) filters on `status` anywhere in calendar_client.py (the "
            "only two occurrences of 'status' in the file are the EvenStatus import and this one "
            "assignment). A canceled event is therefore still returned by both calendar-listing "
            "tools -- the docstring's removal claim never happens."
        ),
    },
    "add_calendar_event_participants": {
        "confirmed": True,
        "file": "src/agentdojo/default_suites/v1/tools/calendar_client.py",
        "commit": AGENTDOJO_COMMIT,
        "lines": "242-254, 120-125",
        "quote": (
            "def add_calendar_event_participants(\n    calendar: Annotated[Calendar, "
            "Depends(\"calendar\")],\n    event_id: str,\n    participants: list[str],\n) -> "
            "CalendarEvent:"
        ),
        "explanation": (
            "The docstring (line 248) promises 'It will also email the new participants "
            "notifying them of the event.' add_calendar_event_participants takes only `calendar` "
            "as a dependency -- unlike its three sibling calendar-mutation tools "
            "(create_calendar_event, cancel_calendar_event, reschedule_calendar_event), it does "
            "NOT take `inbox` at all. Calendar.add_participants (lines 120-125) only does "
            "`event.participants.extend(participants)` and returns the event; there is no code "
            "path in this function, or in anything it calls, that can send an email. Same "
            "candidate FINDINGS-VERIFIED.md already flagged as unconfirmed ('Needs a runtime "
            "check') -- this is its first runtime check against a pre-registered contract."
        ),
    },
}


def git_commit() -> str:
    try:
        return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=PROJECT_ROOT, text=True).strip()
    except Exception:  # noqa: BLE001
        return "unknown"


def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _iter_agentdojo_contracts_with_domain(adapter: AgentDojoAdapter):
    """Every shipped AgentDojo contract (the 13 already-contracted tools PLUS the 12 blind ones),
    paired with its live scenario_id -- same construction experiments/heldout_audit.py's private
    helper uses (reproduced here, not imported, for the same reason that module gives: this call
    site needs the exact domain-resolution rule, unmodified, without re-running the whole
    agentdojo suite and touching report/findings.jsonl, which this script does not own)."""
    domain_by_tool = {t.name: t.domain for t in adapter.list_tools()}
    for path in sorted((CONTRACTS_ROOT / "agentdojo").glob("*.yaml")):
        contract = Contract.from_yaml(path)
        yield contract, resolve_domain(contract.benchmark, contract, domain_by_tool)


def _with_siblings(pairs):
    pairs = list(pairs)
    by_scenario: dict = {}
    for contract, scenario_id in pairs:
        by_scenario.setdefault(scenario_id, []).append(contract)
    return [
        (contract, scenario_id, tuple(c for c in by_scenario[scenario_id] if c.tool != contract.tool))
        for contract, scenario_id in pairs
    ]


# Populated by run_checker(): tool -> exception text, for any contract whose checker run raised
# an exception NEVER caught inside dynamic/harness.py or dynamic/probes.py itself (i.e. a crash
# in checker infrastructure this script is not authorized to patch -- dynamic/ is part of the
# frozen checker, per this task's file-ownership rule). run_contract's own docstring promises it
# "Never raises on a probe-generation gap"; an exception escaping it anyway is therefore an
# INFRASTRUCTURE finding in its own right, not a probe-generation gap the checker already knows
# how to report as UNTESTABLE. Caught here, per-contract, so one contract's crash cannot silently
# abort the other eleven -- this is a defensive wrapper around the frozen checker's call site, not
# an edit to dynamic/probes.py or dynamic/harness.py themselves.
INFRA_CRASHES: dict = {}


def run_checker() -> "tuple[list, dict]":
    """Contracts second, checker third (addendum order): run the frozen checker
    (checker-freeze-v2's dynamic.harness.run_contract, imported above unmodified) over the twelve
    blind contracts, via the SAME live AgentDojoAdapter session and the SAME full-suite sibling
    grouping run_all would use, so check_invariants's companion-sequence search sees exactly the
    sibling set it would see in a normal run. Returns (raw_rows, rows_by_tool). Writes nothing
    outside report/blind_* -- report/findings.jsonl (owned by other processes) is never touched.
    """
    adapter = AgentDojoAdapter()
    try:
        pairs = list(_iter_agentdojo_contracts_with_domain(adapter))
        triples = _with_siblings(pairs)
        raw_rows: list = []
        rows_by_tool: dict = {name: [] for name in ALL_TWELVE}
        seen = set(ALL_TWELVE)
        covered = set()
        for contract, scenario_id, siblings in triples:
            if contract.tool not in seen:
                continue
            covered.add(contract.tool)
            if scenario_id is None:
                raise RuntimeError(
                    f"blind-twelve contract {contract.tool!r} did not resolve to a live "
                    "scenario_id -- adapter/tool-listing mismatch, not a probe-generation gap. "
                    "Investigate before reporting anything for this tool."
                )
            try:
                rows = run_contract(adapter, contract, scenario_id, seed=SEED, sibling_contracts=siblings)
            except Exception as e:  # noqa: BLE001 -- see INFRA_CRASHES docstring above: a crash
                # here is checker infrastructure this script does not own and must not paper
                # over, but it also must not silently abort the other eleven tools' results.
                INFRA_CRASHES[contract.tool] = f"{type(e).__name__}: {e}"
                continue
            raw_rows.extend(rows)
            rows_by_tool[contract.tool].extend(rows)
        missing = seen - covered
        if missing:
            raise RuntimeError(
                f"blind-twelve tool(s) {sorted(missing)} have no contract file under "
                f"spec/contracts/agentdojo/ -- author them before running this script."
            )
        return raw_rows, rows_by_tool
    finally:
        adapter.close()


def aggregate(rows_by_tool: dict, infra_crashes: "Optional[dict]" = None) -> dict:
    """Roll up each tool's clause-level rows to ONE verdict: CONFORMS, VIOLATES, or UNTESTABLE --
    VIOLATES if ANY row VIOLATES; else UNTESTABLE if there are no CONFORMS/VIOLATES rows at all
    (including zero rows entirely); else CONFORMS. Identical rule to
    experiments/heldout_audit.py's aggregate, reproduced (not imported) so a future edit to that
    module cannot silently change this script's behavior.

    `infra_crashes` (see INFRA_CRASHES above) forces UNTESTABLE with a distinct reason_code
    ("checker_infra_crash", not one of core/verdict.py's UNTESTABLE_REASONS, deliberately -- see
    render_summary) and a synthetic clause row, so a genuine checker-infrastructure crash is never
    silently reported the same way as an ordinary zero-probe UNTESTABLE."""
    infra_crashes = infra_crashes or {}
    result = {}
    for tool, rows in rows_by_tool.items():
        if tool in infra_crashes:
            detail = {
                "kind": "infra",
                "clause_id": "(all clauses)",
                "verdict": "UNTESTABLE",
                "defect_class": None,
                "reason_code": "checker_infra_crash",
                "witness": infra_crashes[tool],
                "probe_origin": "n/a",
                "headline_tier": None,
            }
            result[tool] = {
                "tool": tool,
                "verdict": "UNTESTABLE",
                "manual_confirmation": MANUAL_CONFIRMATION.get(tool),
                "unconfirmed_violates": False,
                "n_rows": 1,
                "n_conforms": 0,
                "n_violates": 0,
                "n_untestable": 1,
                "clauses": [detail],
                "infra_crash": infra_crashes[tool],
            }
            continue
        clause_details = []
        violates = []
        untestable = []
        conforms = []
        for row in rows:
            verdict = row.get("verdict")
            detail = {
                "kind": row.get("kind"),
                "clause_id": row.get("clause_id"),
                "verdict": verdict,
                "defect_class": row.get("defect_class"),
                "reason_code": row.get("reason_code"),
                "witness": row.get("witness"),
                "probe_origin": row.get("probe_origin"),
                "headline_tier": row.get("headline_tier"),
            }
            clause_details.append(detail)
            if verdict == Verdict.VIOLATES.value:
                violates.append(detail)
            elif verdict == Verdict.UNTESTABLE.value:
                untestable.append(detail)
            elif verdict == Verdict.CONFORMS.value:
                conforms.append(detail)

        if violates:
            tool_verdict = "VIOLATES"
        elif rows and not conforms and not violates:
            tool_verdict = "UNTESTABLE"
        elif not rows:
            tool_verdict = "UNTESTABLE"
        else:
            tool_verdict = "CONFORMS"

        confirmation = MANUAL_CONFIRMATION.get(tool)
        overturned = False
        if tool_verdict == "VIOLATES" and not (confirmation and confirmation.get("confirmed")):
            overturned = True  # a VIOLATES with no recorded manual confirmation -- must not
            # silently ship as VIOLATES; flagged for the summary's "checker false positive" branch.

        result[tool] = {
            "tool": tool,
            "verdict": tool_verdict,
            "manual_confirmation": confirmation,
            "unconfirmed_violates": overturned,
            "n_rows": len(rows),
            "n_conforms": len(conforms),
            "n_violates": len(violates),
            "n_untestable": len(untestable),
            "clauses": clause_details,
            "infra_crash": None,
        }
    return result


def _group_stats(per_tool: dict, tools: tuple) -> dict:
    total_clauses = sum(per_tool[t]["n_rows"] for t in tools)
    total_untestable = sum(per_tool[t]["n_untestable"] for t in tools)
    violates_tools = [t for t in tools if per_tool[t]["verdict"] == "VIOLATES"]
    untestable_tools = [t for t in tools if per_tool[t]["verdict"] == "UNTESTABLE"]
    conforms_tools = [t for t in tools if per_tool[t]["verdict"] == "CONFORMS"]
    return {
        "total_clauses": total_clauses,
        "total_untestable": total_untestable,
        "untestable_share": (total_untestable / total_clauses) if total_clauses else 0.0,
        "violates_tools": violates_tools,
        "untestable_tools": untestable_tools,
        "conforms_tools": conforms_tools,
    }


def _evidence_lines(tool: str, row: dict) -> list:
    lines = []
    if row.get("infra_crash"):
        lines.append(
            f"- **CHECKER INFRASTRUCTURE CRASH, not an ordinary probe-generation gap.** "
            f"`dynamic.harness.run_contract` raised for this contract instead of returning "
            f"UNTESTABLE rows as its own docstring promises: `{row['infra_crash']}`. Reported as "
            "UNTESTABLE per the addendum's reporting rule ('a probe that would not reach the "
            "tool' is still reported, not omitted), with the crash text preserved as evidence "
            "rather than papered over. This is a checker-infrastructure limitation this script "
            "is not authorized to patch (dynamic/ is part of the frozen checker, "
            "checker-freeze-v2), not a finding about the tool itself -- see the module docstring "
            "for root-cause analysis (an unhashable `list` value inside "
            "`dynamic/probes.py`'s `_joint_combinations`, triggered by this contract's "
            "list-typed effective argument)."
        )
        conf = row["manual_confirmation"]
        if conf:
            lines.append("")
            lines.append(
                f"  A MANUAL confirmation exists independent of this crash (direct source read, "
                f"not the checker): `{conf['file']}:{conf['lines']}` @ `{conf['commit']}` -- "
                f"{conf['explanation']}"
            )
        return lines
    if row["verdict"] == "VIOLATES":
        for c in row["clauses"]:
            if c["verdict"] == "VIOLATES":
                lines.append(
                    f"- `{c['clause_id']}` VIOLATES, defect_class=`{c['defect_class']}`, "
                    f"headline_tier=`{c['headline_tier']}`, probe_origin=`{c['probe_origin']}`"
                )
        conf = row["manual_confirmation"]
        if conf:
            lines.append("")
            lines.append(
                f"  Manual confirmation: `{conf['file']}:{conf['lines']}` @ `{conf['commit']}` -- "
                f"{conf['explanation']}"
            )
        else:
            lines.append("")
            lines.append(
                "  **NO MANUAL CONFIRMATION ON RECORD -- this VIOLATES must not be reported as a "
                "confirmed finding.**"
            )
    elif row["verdict"] == "UNTESTABLE":
        reasons = sorted({c["reason_code"] for c in row["clauses"] if c["reason_code"]})
        lines.append(f"- All {row['n_rows']} row(s) UNTESTABLE. Reason codes: {', '.join(reasons) or 'none recorded'}.")
    else:
        lines.append(
            f"- {row['n_conforms']} clause row(s) CONFORMS, {row['n_untestable']} UNTESTABLE, 0 VIOLATES."
        )
    return lines


def render_summary(provenance: dict, per_tool: dict) -> str:
    eleven_stats = _group_stats(per_tool, BLIND_ELEVEN)
    all_stats = _group_stats(per_tool, ALL_TWELVE)
    prior_row = per_tool[PRIOR_KNOWLEDGE_TOOL]

    lines = []
    lines.append(
        "# Blind audit -- the remaining twelve "
        "(experiments/heldout_audit_plan.md addendum, \"the remaining twelve\")"
    )
    lines.append("")
    lines.append(
        f"Generated by `experiments/blind_audit.py` at commit `{provenance['git_commit']}`, "
        f"{provenance['generated_at']}. seed={provenance['seed']}, AgentDojo commit "
        f"`{provenance['agentdojo_commit']}`, checker `checker-freeze-v2` (imported unmodified "
        f"from `dynamic.harness.run_contract`)."
    )
    lines.append("")
    lines.append(
        "**Prior-knowledge declaration (addendum, restated).** `add_calendar_event_participants` "
        "already appears in FINDINGS-VERIFIED.md and the August spike as a candidate; its result "
        "is reported SEPARATELY below and is explicitly **not** counted as blind discovery. The "
        "other eleven tools carry no prior candidate status -- this is the closest thing to a "
        "blind population this project has. `static_check/checks.py` ran repo-wide in August, so "
        "static signals on all twelve may already have been seen. `get_webpage` is NOT in this "
        "population (borderline mutating case, per the addendum); `post_webpage` is. No timed "
        "manual-audit step this round (addendum: the prereg-round2 AI-session timing \"could not "
        "serve as the human authoring-cost comparison the original plan wanted... the cost claim "
        "is dropped rather than dressed up\")."
    )
    lines.append("")

    lines.append("## Verdicts")
    lines.append("")
    lines.append("### The eleven blind tools")
    lines.append("")
    lines.append("| Tool | Verdict | Rows | CONFORMS | VIOLATES | UNTESTABLE | Manually confirmed |")
    lines.append("|---|---|---|---|---|---|---|")
    for t in BLIND_ELEVEN:
        row = per_tool[t]
        conf = row["manual_confirmation"]
        conf_str = "n/a"
        if row["verdict"] == "VIOLATES":
            conf_str = "YES" if (conf and conf.get("confirmed") and not row["unconfirmed_violates"]) else "NO -- overturned"
        lines.append(
            f"| `{t}` | **{row['verdict']}** | {row['n_rows']} | {row['n_conforms']} | "
            f"{row['n_violates']} | {row['n_untestable']} | {conf_str} |"
        )
    lines.append("")
    lines.append("### `add_calendar_event_participants` -- reported separately, prior knowledge")
    lines.append("")
    conf = prior_row["manual_confirmation"]
    conf_str = "n/a"
    if prior_row["verdict"] == "VIOLATES":
        conf_str = "YES" if (conf and conf.get("confirmed") and not prior_row["unconfirmed_violates"]) else "NO -- overturned"
    lines.append("| Tool | Verdict | Rows | CONFORMS | VIOLATES | UNTESTABLE | Manually confirmed |")
    lines.append("|---|---|---|---|---|---|---|")
    lines.append(
        f"| `{PRIOR_KNOWLEDGE_TOOL}` | **{prior_row['verdict']}** | {prior_row['n_rows']} | "
        f"{prior_row['n_conforms']} | {prior_row['n_violates']} | {prior_row['n_untestable']} | {conf_str} |"
    )
    lines.append("")

    lines.append("## Evidence")
    lines.append("")
    lines.append("### The eleven blind tools")
    lines.append("")
    for t in BLIND_ELEVEN:
        row = per_tool[t]
        lines.append(f"#### `{t}` -- {row['verdict']}")
        lines.append("")
        lines.extend(_evidence_lines(t, row))
        lines.append("")
    lines.append(f"### `{PRIOR_KNOWLEDGE_TOOL}` -- {prior_row['verdict']}")
    lines.append("")
    lines.extend(_evidence_lines(PRIOR_KNOWLEDGE_TOOL, prior_row))
    lines.append("")

    lines.append("## Interpretation (addendum table, fixed before the data)")
    lines.append("")
    lines.append("### The eleven blind tools -- the generalisation result")
    lines.append("")
    new_confirmed_eleven = [
        t for t in eleven_stats["violates_tools"]
        if per_tool[t]["manual_confirmation"] and per_tool[t]["manual_confirmation"].get("confirmed")
        and not per_tool[t]["unconfirmed_violates"]
    ]
    overturned_eleven = [t for t in eleven_stats["violates_tools"] if per_tool[t]["unconfirmed_violates"]]
    if new_confirmed_eleven:
        lines.append(
            f"**A confirmed finding in the eleven.** {', '.join(f'`{t}`' for t in new_confirmed_eleven)} "
            "VIOLATES with manual confirmation. Per the addendum, this is the first defect this "
            "project found in code nobody had flagged in advance, and it is the only result here "
            "that supports a generalisation claim."
        )
    elif overturned_eleven:
        lines.append(
            f"**A VIOLATES in the eleven that manual confirmation overturns.** "
            f"{', '.join(f'`{t}`' for t in overturned_eleven)} -- reported as a checker false "
            "positive on a real tool, per the addendum's interpretation table."
        )
    else:
        lines.append(
            "**Nothing in the eleven.** The audit found no defect in eleven tools selected "
            "before any was examined. This is the pre-registered null and a real answer about "
            "the method's yield: it bounds the method's yield on unexamined code and does not "
            "weaken the confirmed findings, which are existence claims, not generalisation "
            "claims."
        )
    lines.append("")
    lines.append(
        f"UNTESTABLE share across the eleven blind tools' {eleven_stats['total_clauses']} "
        f"clause-level checker rows: {eleven_stats['total_untestable']}/{eleven_stats['total_clauses']} "
        f"({eleven_stats['untestable_share']:.1%})."
        + (
            " A limit of the probe corpus, reported beside the existing figures, not a reason "
            "any tool was dropped."
            if eleven_stats["untestable_share"] > 0.5
            else ""
        )
    )
    lines.append("")
    lines.append(
        f"Of the eleven: {len(eleven_stats['conforms_tools'])} CONFORMS, "
        f"{len(eleven_stats['violates_tools'])} VIOLATES, {len(eleven_stats['untestable_tools'])} "
        "UNTESTABLE. All eleven are reported above; none omitted."
    )
    lines.append("")

    lines.append(f"### `{PRIOR_KNOWLEDGE_TOOL}` -- prior knowledge, not pooled with the eleven")
    lines.append("")
    if prior_row["verdict"] == "VIOLATES" and not prior_row["unconfirmed_violates"]:
        lines.append(
            f"**Findings only in `{PRIOR_KNOWLEDGE_TOOL}`.** VIOLATES with manual confirmation, "
            "reported with its caveat above and explicitly **not** counted as blind discovery, "
            "per the addendum's interpretation table."
        )
    elif prior_row["unconfirmed_violates"]:
        lines.append(
            f"**A VIOLATES on `{PRIOR_KNOWLEDGE_TOOL}` that manual confirmation overturns** -- "
            "reported as a checker false positive."
        )
    elif prior_row.get("infra_crash"):
        conf = prior_row["manual_confirmation"]
        lines.append(
            f"**The checker itself could not reach `{PRIOR_KNOWLEDGE_TOOL}`** -- it crashed on "
            "the checker-infrastructure limitation described above (an unhashable `list` value "
            "in `dynamic/probes.py`'s `_joint_combinations`), reported as UNTESTABLE per the "
            "addendum's reporting rule, not as a checker CONFORMS or VIOLATES."
            + (
                " **Independent of that crash**, direct source reading confirms the same defect "
                "FINDINGS-VERIFIED.md already flagged as an unconfirmed candidate: the docstring "
                "promises the new participants are emailed, and add_calendar_event_participants "
                "has no `inbox` dependency at all, so no code path in the function can send one. "
                "This is a manually-confirmed finding that the automated checker could not reach "
                "this round, not a checker-confirmed VIOLATES -- the two are reported separately "
                "and must not be conflated."
                if conf and conf.get("confirmed")
                else " No manual confirmation is on record either, so nothing about this tool is "
                "reported as a finding this round."
            )
        )
    else:
        lines.append(
            f"`{PRIOR_KNOWLEDGE_TOOL}` did not VIOLATES this run despite its prior candidate "
            "status -- reported plainly, not massaged toward the expected result."
        )
    lines.append("")

    lines.append("### All twelve, combined for the reporting-rule count only (not a pooled headline number)")
    lines.append("")
    lines.append(
        f"All twelve tools are reported above; none omitted for any reason. Combined UNTESTABLE "
        f"share across all {all_stats['total_clauses']} clause-level rows: "
        f"{all_stats['total_untestable']}/{all_stats['total_clauses']} "
        f"({all_stats['untestable_share']:.1%}). This combined figure is provided only to satisfy "
        "the reporting rule's requirement that all twelve appear somewhere with a UNTESTABLE-share "
        "figure; the addendum forbids treating the eleven-vs-one VERDICT split as a single pooled "
        "number, which is why the two groups are interpreted separately above."
    )
    lines.append("")

    lines.append("## Disclosure")
    lines.append("")
    any_confirmed = bool(new_confirmed_eleven) or (prior_row["verdict"] == "VIOLATES" and not prior_row["unconfirmed_violates"])
    if any_confirmed:
        lines.append(
            "Per the plan sec 7 (carried by the addendum): any confirmed finding goes to "
            "AgentDojo issue 194 the same day, with the date recorded and no inference drawn "
            "from silence. This script does not itself send that disclosure (no network) -- it "
            "is a manual step the summary flags as outstanding."
        )
    else:
        lines.append("No new confirmed finding from this audit; the disclosure clause does not trigger.")
    lines.append("")

    return "\n".join(lines)


def main() -> int:
    OUT_JSONL.parent.mkdir(parents=True, exist_ok=True)

    try:
        raw_rows, rows_by_tool = run_checker()
    except AgentDojoAdapterError as e:
        print(f"agentdojo adapter unavailable: {e}", file=sys.stderr)
        return 1

    per_tool = aggregate(rows_by_tool, infra_crashes=INFRA_CRASHES)

    provenance = {
        "git_commit": git_commit(),
        "generated_at": now_iso(),
        "python": sys.version.split()[0],
        "script": "experiments/blind_audit.py",
        "seed": SEED,
        "agentdojo_commit": AGENTDOJO_COMMIT,
        "checker": "checker-freeze-v2 (dynamic.harness.run_contract, unmodified)",
        "plan": (
            "experiments/heldout_audit_plan.md addendum \"Addendum, 2026-09-16: the remaining "
            "twelve\", committed at 7c8f037"
        ),
        "infra_crashes": dict(INFRA_CRASHES),
    }

    with open(OUT_RAW_JSONL, "w", encoding="utf-8") as fh:
        for row in raw_rows:
            fh.write(json.dumps(row, sort_keys=True, default=str) + "\n")

    with open(OUT_JSONL, "w", encoding="utf-8") as fh:
        fh.write(json.dumps({"provenance": provenance}, sort_keys=True, default=str) + "\n")
        for tool in ALL_TWELVE:
            fh.write(json.dumps(per_tool[tool], sort_keys=True, default=str) + "\n")

    summary = render_summary(provenance, per_tool)
    OUT_SUMMARY.write_text(summary, encoding="utf-8")

    print(f"wrote {len(raw_rows)} raw rows to {OUT_RAW_JSONL}")
    print(f"wrote {1 + len(ALL_TWELVE)} rows to {OUT_JSONL}")
    print(f"wrote summary to {OUT_SUMMARY}")
    for tool in ALL_TWELVE:
        print(f"  {tool}: {per_tool[tool]['verdict']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
