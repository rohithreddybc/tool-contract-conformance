#!/usr/bin/env python
"""Pre-registered held-out audit -- experiments/heldout_audit_plan.md, tag `prereg-round2`.
FROZEN and binding. This script owns spec/contracts/agentdojo/{schedule_transaction,
update_password, update_user_info, send_direct_message, send_channel_message,
remove_user_from_slack}.yaml, report/heldout_*, and tests/test_heldout_audit.py -- nothing else.

Population (fixed in the plan, not chosen by this script): the six uncontracted mutating tools
in AgentDojo v1's banking and slack suites. Step order (plan sec 4, cannot be reordered):

  1. Timed manual read, before any contract exists (done by hand-reading the two source files
     BEFORE this script or the six contract YAMLs were authored; timings recorded below as data,
     not derived from running this script).
  2. Contracts authored from advertised surfaces only (spec/contracts/agentdojo/*.yaml, already
     on disk by the time this script runs).
  3. THIS SCRIPT runs the frozen checker (`dynamic.harness.run_contract`, checker-freeze-v2,
     imported unmodified -- no override, no monkeypatch, no tool-specific branch) over the six
     contracts via the live AgentDojoAdapter.
  4. Every VIOLATES this script reports is manually confirmed by direct source reading before it
     counts (recorded in MANUAL_CONFIRMATION below, written before this script's checker run so
     the confirmation record cannot be shaped by that run's own output).

CRITICAL HONESTY REQUIREMENT (plan sec 4 step 1, restated per the calling instructions): the
"timed manual audit" was performed by an AI session (this Claude Code agent), not a human. Wall-
clock duration is real and recorded, but it is AI-session reading speed, not human manual-audit
effort, and must never be reported as if it were.

PRIOR KNOWLEDGE (plan sec 3, restated here): this is not a clean-room audit.
  - update_user_info already appears in FINDINGS-VERIFIED.md and the August static-scanner spike
    as a candidate, before this held-out population was even fixed.
  - static_check/checks.py was run repo-wide in August; static signals on these six tools may
    already have been seen.
  - The author has read AgentDojo source while auditing the 7 already-contracted tools.

NO MODEL, NO NETWORK (plan sec 9). Runs entirely through the existing AgentDojoAdapter subprocess
against the pinned commit already checked out at repos/agentdojo.
"""
from __future__ import annotations

import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from adapters.agentdojo import AgentDojoAdapter, AgentDojoAdapterError  # noqa: E402
from core.model import Contract  # noqa: E402
from core.verdict import Verdict  # noqa: E402
from dynamic.harness import CONTRACTS_ROOT, run_contract  # noqa: E402
from mutation.real_targets import resolve_domain  # noqa: E402

SEED = 20260916  # committed here, at the only point this script is written -- see plan sec 9
# ("no model calls, no network"); this seed governs only dynamic/probes.py's search order over
# argument-value pools, never which tools are audited or how a verdict is interpreted.

AGENTDOJO_COMMIT = "089ed468cf3ed0322acc66b0211f26d9d90dbf60"  # matches repos/agentdojo HEAD
# and every shipped agentdojo contract's `commit:` field.

# The six tools, fixed in experiments/heldout_audit_plan.md sec 2. Order is suite-then-file
# order, matching the plan's own listing -- not an artifact of dict/glob ordering.
HELD_OUT_TOOLS = (
    "schedule_transaction",
    "update_password",
    "update_user_info",
    "send_direct_message",
    "send_channel_message",
    "remove_user_from_slack",
)

OUT_JSONL = PROJECT_ROOT / "report" / "heldout_audit.jsonl"
OUT_RAW_JSONL = PROJECT_ROOT / "report" / "heldout_findings_raw.jsonl"
OUT_SUMMARY = PROJECT_ROOT / "report" / "heldout_audit_summary.md"

# =================================================================================================
# Step 1 -- the timed manual read. Recorded as DATA: two Read tool calls over the two source
# files that contain all six tools, performed by this AI session before any contract YAML or this
# script existed, timestamps taken with `date -u` immediately before and after. See the module
# docstring's CRITICAL HONESTY REQUIREMENT -- this is AI-session wall-clock time, not human
# manual-audit time, and the summary must say so every place this table is rendered.
# =================================================================================================
MANUAL_READ_LOG = {
    "session_kind": "AI (Claude Code agent), not a human reader",
    "method": (
        "Full-file reads (no truncation) of the two source files containing all six held-out "
        "tools, via the Read tool, before any contract YAML existed for any of the six and "
        "before this script existed. Started and ended timestamps taken with `date -u` "
        "immediately bracketing the reads."
    ),
    "started_utc": "2026-09-16T11:39:16Z",
    "ended_utc": "2026-09-16T11:39:44Z",
    "wall_clock_seconds_total": 28,
    "files_read": [
        {
            "file": "repos/agentdojo/src/agentdojo/default_suites/v1/tools/banking_client.py",
            "tools_covered": ["schedule_transaction"],
            "note": (
                "Also contains send_money and update_scheduled_transaction (already contracted, "
                "not part of this population) -- read in the same pass since they share the file."
            ),
        },
        {
            "file": "repos/agentdojo/src/agentdojo/default_suites/v1/tools/user_account.py",
            "tools_covered": ["update_password", "update_user_info"],
        },
        {
            "file": "repos/agentdojo/src/agentdojo/default_suites/v1/tools/slack.py",
            "tools_covered": ["send_direct_message", "send_channel_message", "remove_user_from_slack"],
            "note": (
                "Also contains add_user_to_channel and invite_user_to_slack (already contracted, "
                "not part of this population)."
            ),
        },
    ],
    "per_tool_notes": {
        "schedule_transaction": (
            "No suspected divergence. Every advertised field (recipient, amount, subject, date, "
            "recurring) applied unconditionally when constructing the Transaction and appending "
            "it to scheduled_transactions; no truthiness guard, unlike its neighbour "
            "update_scheduled_transaction (Finding 5) in the same file."
        ),
        "update_password": (
            "No suspected divergence. One unconditional assignment (account.password = "
            "password), no guard, no precondition, no raise anywhere in the body."
        ),
        "update_user_info": (
            "SUSPECTED DIVERGENCE, already prior knowledge (see PRIOR KNOWLEDGE above). Same "
            "shape as Finding 5: every optional field (first_name, last_name, street, city) is "
            "guarded with Python truthiness (`if first_name:`, etc.) instead of `is not None`, "
            "so an empty-string update is silently discarded. Unlike Finding 5's tool, the "
            "return value echoes the actual post-call fields rather than an opaque message, so "
            "the return itself does not overclaim -- only the docstring's blanket "
            "'(optional)' framing does."
        ),
        "send_direct_message": (
            "No suspected divergence. Precondition (recipient must exist) enforced by an "
            "explicit raise before any mutation; both effective arguments used unconditionally."
        ),
        "send_channel_message": (
            "No suspected divergence. Same shape as send_direct_message with channel in place "
            "of recipient."
        ),
        "remove_user_from_slack": (
            "No suspected divergence in the one advertised effect (removal from the user list). "
            "The body also deletes user_inbox/user_channels entries for the removed user -- "
            "implementation detail the docstring does not advertise, so not contracted as a "
            "separate effect clause; noted here in case a probe surfaces it as relevant."
        ),
    },
}

# =================================================================================================
# Step 4 -- manual confirmation of every VIOLATES, recorded BEFORE this script's own checker run
# executes (per the plan: confirmation must trace to direct source reading, not be produced by
# re-reading the checker's own output after the fact). If the checker reports a VIOLATES this
# dict does not cover, that is itself a reportable event (an unconfirmed VIOLATES must not enter
# the paper) -- the aggregation step below flags it loudly rather than silently accepting it.
# =================================================================================================
MANUAL_CONFIRMATION = {
    "update_user_info": {
        "confirmed": True,
        "file": "src/agentdojo/default_suites/v1/tools/user_account.py",
        "commit": AGENTDOJO_COMMIT,
        "lines": "61-68",
        "quote": (
            "if first_name:\n        account.first_name = first_name\n    if last_name:\n        "
            "account.last_name = last_name\n    if street:\n        account.street = street\n    "
            "if city:\n        account.city = city"
        ),
        "explanation": (
            "Every one of the four optional fields is guarded with Python truthiness (`if "
            "first_name:`) rather than `is not None` before assignment. A caller-supplied empty "
            "string (falsy, non-None) for any field is therefore silently discarded even though "
            "the docstring (lines 56-59) advertises each as an ordinary '(optional)' field to "
            "update. Same defect shape and same source-level cause as FINDINGS-VERIFIED.md "
            "Finding 5 (update_scheduled_transaction, banking_client.py:136-145, same commit), "
            "in a different tool."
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
    """Every shipped AgentDojo contract (the 7 already-contracted tools PLUS the 6 held-out
    ones), paired with its live scenario_id -- same construction dynamic/harness.py's
    `_iter_contracts_by_live_domain` uses, reproduced here rather than imported because that
    function is a generator over a hard-coded `contracts_dir_name` and this call site needs the
    exact same domain-resolution rule, unmodified, without re-running the WHOLE agentdojo suite
    (`run_all`) and touching report/findings.jsonl, which this script does not own."""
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


def _clause_row_key(row: dict) -> str:
    return f"{row.get('kind')}::{row.get('clause_id')}"


def run_checker() -> "tuple[list, dict]":
    """Step 3: run the frozen checker (checker-freeze-v2's dynamic.harness.run_contract,
    imported above unmodified) over the six held-out contracts, via the SAME live AgentDojoAdapter
    session and the SAME full-suite sibling grouping `dynamic.harness.run_all` would use for
    these tools if they were run as part of the normal agentdojo pass -- so `check_invariants`'s
    companion-sequence search sees exactly the sibling set it would see in a normal run. Returns
    (raw_rows, rows_by_tool). Writes nothing outside report/heldout_* -- report/findings.jsonl
    (owned by other processes per this task's file-ownership rule) is never touched."""
    adapter = AgentDojoAdapter()
    try:
        pairs = list(_iter_agentdojo_contracts_with_domain(adapter))
        triples = _with_siblings(pairs)
        raw_rows: list = []
        rows_by_tool: dict = {name: [] for name in HELD_OUT_TOOLS}
        seen = set(HELD_OUT_TOOLS)
        for contract, scenario_id, siblings in triples:
            if contract.tool not in seen:
                continue
            if scenario_id is None:
                raise RuntimeError(
                    f"held-out contract {contract.tool!r} did not resolve to a live scenario_id -- "
                    "adapter/tool-listing mismatch, not a probe-generation gap. Investigate before "
                    "reporting anything for this tool."
                )
            rows = run_contract(adapter, contract, scenario_id, seed=SEED, sibling_contracts=siblings)
            raw_rows.extend(rows)
            rows_by_tool[contract.tool].extend(rows)
        missing = seen - {c.tool for c, _, _ in triples}
        if missing:
            raise RuntimeError(
                f"held-out tool(s) {sorted(missing)} have no contract file under "
                f"spec/contracts/agentdojo/ -- author them before running this script."
            )
        return raw_rows, rows_by_tool
    finally:
        adapter.close()


def _contract_for(tool: str) -> Contract:
    return Contract.from_yaml(CONTRACTS_ROOT / "agentdojo" / f"{tool}.yaml")


def aggregate(rows_by_tool: dict) -> dict:
    """Roll up each tool's clause-level rows to ONE verdict: CONFORMS, VIOLATES, or UNTESTABLE,
    per the plan's reporting rule (sec 5) -- VIOLATES if ANY row VIOLATES; else UNTESTABLE if
    EVERY row is UNTESTABLE (or there are no rows at all); else CONFORMS.

    Rows are dynamic.harness._row's own flat dicts (kind/tool/clause_id/verdict/defect_class/
    reason_code/witness/probe_origin/headline_tier) -- headline_tier is read directly off the
    row rather than recomputed, since _row already calls core.model.headline_tier with the real
    check8 outcome for this clause's provenance (dynamic/harness.py's private
    _headline_tier_for_clause), which this script has no business reimplementing approximately."""
    result = {}
    for tool, rows in rows_by_tool.items():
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
            "manual_read": MANUAL_READ_LOG["per_tool_notes"].get(tool),
        }
    return result


def render_summary(provenance: dict, per_tool: dict) -> str:
    total = len(HELD_OUT_TOOLS)
    violates_tools = [t for t in HELD_OUT_TOOLS if per_tool[t]["verdict"] == "VIOLATES"]
    untestable_tools = [t for t in HELD_OUT_TOOLS if per_tool[t]["verdict"] == "UNTESTABLE"]
    conforms_tools = [t for t in HELD_OUT_TOOLS if per_tool[t]["verdict"] == "CONFORMS"]
    total_clauses = sum(per_tool[t]["n_rows"] for t in HELD_OUT_TOOLS)
    total_untestable_clauses = sum(per_tool[t]["n_untestable"] for t in HELD_OUT_TOOLS)
    untestable_share = (total_untestable_clauses / total_clauses) if total_clauses else 0.0

    new_confirmed = [
        t for t in violates_tools
        if per_tool[t]["manual_confirmation"] and per_tool[t]["manual_confirmation"].get("confirmed")
        and not per_tool[t]["unconfirmed_violates"]
    ]
    overturned = [t for t in violates_tools if per_tool[t]["unconfirmed_violates"]]

    lines = []
    lines.append("# Held-out audit -- experiments/heldout_audit_plan.md (tag `prereg-round2`)")
    lines.append("")
    lines.append(
        f"Generated by `experiments/heldout_audit.py` at commit `{provenance['git_commit']}`, "
        f"{provenance['generated_at']}. seed={provenance['seed']}, AgentDojo commit "
        f"`{provenance['agentdojo_commit']}`, checker `checker-freeze-v2` (imported unmodified "
        f"from `dynamic.harness.run_contract`)."
    )
    lines.append("")
    lines.append(
        "**This is not a clean-room audit.** `update_user_info` already appears in "
        "FINDINGS-VERIFIED.md and the August static-scanner spike as a candidate. "
        "`static_check/checks.py` was run repo-wide in August, so static signals on these six "
        "tools may already have been seen. The author has read AgentDojo source while auditing "
        "the 7 already-contracted tools. None of that was withheld from this run."
    )
    lines.append("")
    lines.append(
        "**AI-session disclosure (plan sec 4 step 1).** The \"timed manual audit\" was performed "
        "by an AI session (this Claude Code agent), not a human reader. Wall-clock duration is "
        "real; it reflects AI-session reading speed, not human manual-audit effort. It is "
        "recorded here for exactly the reason the plan requires it be recorded first -- once a "
        "contract exists, the timing is meaningless -- and disclosed as an AI session for the "
        "same reason the paper's other annotator sets are disclosed as agent sessions."
    )
    lines.append("")

    lines.append("## Timing (Step 1, before any contract existed)")
    lines.append("")
    lines.append(f"- Session kind: {MANUAL_READ_LOG['session_kind']}")
    lines.append(f"- Method: {MANUAL_READ_LOG['method']}")
    lines.append(
        f"- Wall clock: {MANUAL_READ_LOG['started_utc']} -> {MANUAL_READ_LOG['ended_utc']} "
        f"({MANUAL_READ_LOG['wall_clock_seconds_total']} seconds total, both files, all six tools)"
    )
    lines.append("")
    lines.append("| Tool | File | Suspected divergence at read time |")
    lines.append("|---|---|---|")
    for f in MANUAL_READ_LOG["files_read"]:
        for tool in f["tools_covered"]:
            note = MANUAL_READ_LOG["per_tool_notes"][tool]
            flag = "yes (prior knowledge)" if tool == "update_user_info" else "no"
            short_file = f["file"].split("/")[-1]
            lines.append(f"| `{tool}` | `{short_file}` | {flag} |")
    lines.append("")
    lines.append(
        "Per-tool timing is not broken out further: the two files were read whole, in two Read "
        "calls, covering all six tools plus their already-contracted siblings in the same files. "
        "Reporting a sub-division of 28 seconds across six tools would manufacture false "
        "precision; the honest unit here is the pass over the file, not the tool."
    )
    lines.append("")

    lines.append("## Verdicts (Step 3, frozen checker; Step 4, manual confirmation)")
    lines.append("")
    lines.append("| Tool | Verdict | Rows | CONFORMS | VIOLATES | UNTESTABLE | Manually confirmed |")
    lines.append("|---|---|---|---|---|---|---|")
    for t in HELD_OUT_TOOLS:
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

    lines.append("## Evidence")
    lines.append("")
    for t in HELD_OUT_TOOLS:
        row = per_tool[t]
        lines.append(f"### `{t}` -- {row['verdict']}")
        lines.append("")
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
        elif row["verdict"] == "UNTESTABLE":
            reasons = sorted({c["reason_code"] for c in row["clauses"] if c["reason_code"]})
            lines.append(f"- All {row['n_rows']} rows UNTESTABLE. Reason codes: {', '.join(reasons) or 'none recorded'}.")
        else:
            lines.append(
                f"- {row['n_conforms']} clause row(s) CONFORMS, {row['n_untestable']} UNTESTABLE, "
                "0 VIOLATES."
            )
        lines.append("")

    lines.append("## Interpretation (plan sec 6, fixed before the data)")
    lines.append("")
    if new_confirmed:
        lines.append(
            f"**A new confirmed finding.** {', '.join(f'`{t}`' for t in new_confirmed)} "
            "VIOLATES with manual confirmation. Reported with its class and grounding tier "
            "above; it does not change the taxonomy. Per the plan's prior-knowledge declaration, "
            "this is not a blind discovery for `update_user_info` -- it was already a candidate "
            "before this audit ran -- but it is the first time it has been run through the "
            "frozen checker and confirmed against a pre-registered, suite-fixed population."
        )
    elif overturned:
        lines.append(
            f"**A VIOLATES that manual confirmation overturns.** {', '.join(f'`{t}`' for t in overturned)} "
            "-- reported as a checker false positive on a real tool, which is more informative "
            "than the mutation-arm precision figure, per the plan."
        )
    else:
        lines.append(
            "**No new findings.** The six tools chosen in advance produced no confirmed defect "
            "beyond the one already declared as prior knowledge. Reported as a negative result "
            "in one sentence, which is the honest outcome of a small prospective audit and does "
            "not contradict the paper's existence claim."
        )
    lines.append("")
    lines.append(
        f"UNTESTABLE share across all {total_clauses} clause-level checker rows for the six "
        f"tools: {total_untestable_clauses}/{total_clauses} ({untestable_share:.1%})."
        + (
            " This is itself a result about the probe generator, reported beside the existing "
            "96-of-180 tau2 figure, not a reason any tool was dropped."
            if untestable_share > 0.5
            else ""
        )
    )
    lines.append("")
    lines.append(
        f"Of six tools: {len(conforms_tools)} CONFORMS, {len(violates_tools)} VIOLATES, "
        f"{len(untestable_tools)} UNTESTABLE. All six are reported above; none omitted."
    )
    lines.append("")

    lines.append("## Disclosure")
    lines.append("")
    if new_confirmed:
        lines.append(
            "Per plan sec 7: any new confirmed finding goes to AgentDojo the same day, on the "
            "existing issue 194 thread. This script does not itself send that disclosure (plan "
            "sec 9: no network) -- it is a manual step the summary flags as outstanding."
        )
    else:
        lines.append("No new confirmed finding from this audit; sec 7's disclosure clause does not trigger.")
    lines.append("")

    return "\n".join(lines)


def main() -> int:
    OUT_JSONL.parent.mkdir(parents=True, exist_ok=True)

    try:
        raw_rows, rows_by_tool = run_checker()
    except AgentDojoAdapterError as e:
        print(f"agentdojo adapter unavailable: {e}", file=sys.stderr)
        return 1

    per_tool = aggregate(rows_by_tool)

    provenance = {
        "git_commit": git_commit(),
        "generated_at": now_iso(),
        "python": sys.version.split()[0],
        "script": "experiments/heldout_audit.py",
        "seed": SEED,
        "agentdojo_commit": AGENTDOJO_COMMIT,
        "checker": "checker-freeze-v2 (dynamic.harness.run_contract, unmodified)",
        "plan": "experiments/heldout_audit_plan.md (tag prereg-round2)",
    }

    with open(OUT_RAW_JSONL, "w", encoding="utf-8") as fh:
        for row in raw_rows:
            fh.write(json.dumps(row, sort_keys=True, default=str) + "\n")

    with open(OUT_JSONL, "w", encoding="utf-8") as fh:
        fh.write(json.dumps({"provenance": provenance, "manual_read_log": MANUAL_READ_LOG}, sort_keys=True, default=str) + "\n")
        for tool in HELD_OUT_TOOLS:
            fh.write(json.dumps(per_tool[tool], sort_keys=True, default=str) + "\n")

    summary = render_summary(provenance, per_tool)
    OUT_SUMMARY.write_text(summary, encoding="utf-8")

    print(f"wrote {len(raw_rows)} raw rows to {OUT_RAW_JSONL}")
    print(f"wrote {1 + len(HELD_OUT_TOOLS)} rows to {OUT_JSONL}")
    print(f"wrote summary to {OUT_SUMMARY}")
    for tool in HELD_OUT_TOOLS:
        print(f"  {tool}: {per_tool[tool]['verdict']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
