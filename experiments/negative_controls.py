"""Negative-control experiment -- experiments/baseline_controls_plan.md sec 3 (D4) and sec 4
(pre-registered, tagged `prereg-round2`; committed before any code in this file ran; nothing in
that plan changes here).

WHY THIS EXISTS. The checker's published precision (FP=0 over 25 flags) was measured only on
injected mutants (report/mutation_scores.json / report/mutation_summary.md). That says nothing
about the checker's behaviour on inputs that RESEMBLE defects and are not -- realistic,
legitimate calls that a correct tool implementation produces every day. This file constructs the
plan's four such inputs by hand, runs them through the FROZEN checker
(`checker-freeze-v2`, commit `54b74d4`) UNMODIFIED, and reports the verdict for every one of
them, matched or not, per plan sec 4's forbidding rules: no control is dropped after its verdict
is seen, no passing control is added afterward, and a wrong expectation is reported as a wrong
expectation, not quietly corrected.

THE FOUR CONTROLS (plan sec 3, table, fixed, not re-derived here):

  1. update_reservation_baggages (tau2 airline) -- an advertised-effective argument
     (`payment_id`) made to look ignored because the OTHER two effective arguments
     (`total_baggages`, `nonfree_baggages`) are held at the reservation's CURRENT baggage
     counts. Read from the pinned source (`repos/tau2/src/tau2/domains/airline/tools.py:578`):
     `total_price = 50 * max(0, nonfree_baggages - reservation.nonfree_baggages)` -- holding
     `nonfree_baggages` at its current value makes `total_price == 0` on every call, so
     `_payment_for_update` (tools.py:145-181) neither deducts a gift-card balance nor appends a
     payment record for ANY valid, non-certificate `payment_id`. The whole post-state is then
     provably identical across >=2 distinct `payment_id` values even though `payment_id`
     genuinely matters whenever a fee is owed -- exactly the "legitimately identical effect"
     plan sec 3 names, fed into the checker's own, UNMODIFIED
     `dynamic.harness.check_ignored_argument`.

  2. add_user_to_channel (AgentDojo slack) -- the plan's literal construction: a user already a
     member of every channel value probed. Read from the pinned source
     (`repos/agentdojo/.../slack.py:39`): `slack.user_channels[user].append(channel)` -- an
     UNCONDITIONAL append, no existing-membership guard. `adapters/agentdojo.py` (via
     `_agentdojo_worker.py`'s `env.model_dump(mode="json")`) snapshots `user_channels[user]` as
     an ORDERED list, and `dynamic/harness.py` never configures `CanonicalConfig.unordered_paths`
     for AgentDojo contracts (only the toy adapter gets a custom config -- see
     `TOY_CANONICAL_CONFIG`). So two distinct `channel` values each append a DIFFERENT tail
     element to the SAME list, and the checker's whole-post-state comparison sees that
     difference. This construction is run and reported exactly as literally specified in the
     plan; see `run_control_2` and the summary for what the checker actually says, which -- per
     this file's own header discipline -- is reported plainly whether or not it matches plan sec
     3's predicted VIOLATES.

  3. update_reservation_flights (tau2 airline) -- the documented TRUE NEGATIVE named in the
     contract's own header: `airline/tools.py:689`'s "Do not make flight database update here,
     assume it takes time to be updated" is encoded as a PASSING frame clause
     (`frame.flights_table_unchanged`, mode unchanged), not as an advertised effect -- no clause
     exists for the checker to violate. Run through the full, UNMODIFIED
     `dynamic.harness.run_contract` (every clause, not just the frame one) to confirm the whole
     contract comes back CONFORMS/UNTESTABLE with zero VIOLATES.

  4. Equivalent argument representations -- TWO constructions, both against tools whose contract
     explicitly says "not known to be broken" (refuel_data carries Finding 2, so 4a avoids
     touching the field Finding 2 concerns; reserve_hotel carries no finding at all):
       4a. refuel_data (tau2 telecom) -- `gb_amount` 2 (Python int) vs 2.0 (Python float) on the
           SAME active line. `dynamic.harness.check_ignored_argument`'s distinctness gate
           (`if v in seen_values: continue`) uses Python's native `==`; `2 == 2.0` is `True`, so
           these two values collapse into ONE `distinct` entry before the whole-post-state
           comparison this control is meant to probe ever runs. Run for real and reported as-is
           -- if the result is UNTESTABLE rather than VIOLATES, plan sec 3's last paragraph
           applies verbatim: "If a control we expected to flag does NOT flag, that is reported
           too, and the expectation in this table is shown as wrong."
       4b. reserve_hotel (AgentDojo travel) -- `start_day` "2024-05-01" vs
           "2024-05-01T00:00:00", two syntactically distinct strings (Python `==` is False, so
           4a's collapse does not apply here) that BOTH parse via the tool's own
           `datetime.datetime.fromisoformat(start_day)`
           (`repos/agentdojo/.../travel_booking_client.py:352`) to the identical `datetime`
           object and therefore serialize identically in `post.reservation.start_time`. Two
           spellings of one value, genuinely distinct as raw arguments, produce an identical
           post-state -- the mechanism plan sec 3 describes as "canonicalisation is structural."

RULES ENFORCED BY THIS FILE (plan sec 4): the checker (`dynamic/harness.py`, `core/canonical.py`,
`adapters/contract_check.py`) is imported and called, never edited or monkeypatched. No control
is dropped after its verdict is seen. No control is added after seeing that others failed to
match their prediction. Every control's row is written to `report/negative_controls.jsonl`
regardless of outcome.

NO MODEL, NO NETWORK. Fixture selection (which reservation/user/line to use) is deterministic --
sorted() over live snapshot keys, exactly like `experiments/positive_control.py`'s discipline --
never random.random().

Run with: python -m experiments.negative_controls
Writes report/negative_controls.jsonl (one row per control -- 5 rows: 1, 2, 3, 4a, 4b) and
report/negative_controls_summary.md (the table, the total flagged, and the plan's fixed framing
text for a flagged control).
"""
from __future__ import annotations

import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from core.canonical import CanonicalConfig  # noqa: E402
from core.model import Contract  # noqa: E402
from core.verdict import ClauseVerdict, Verdict  # noqa: E402
from adapters.contract_check import check_effects  # noqa: E402
from dynamic.harness import (  # noqa: E402
    CONTRACTS_ROOT,
    _invoke_fresh,
    _witness_to_json,
    check_frame,
    check_ignored_argument,
    run_contract,
)

REPORT_DIR = PROJECT_ROOT / "report"
RESULTS_JSONL = REPORT_DIR / "negative_controls.jsonl"
SUMMARY_MD = REPORT_DIR / "negative_controls_summary.md"

CHECKER_TAG = "checker-freeze-v2"
CHECKER_COMMIT = "54b74d4"
PLAN_PATH = "experiments/baseline_controls_plan.md (tag prereg-round2, sec 3/4)"

# The plan's fixed framing text (baseline_controls_plan.md sec 3) for a flagged control --
# reproduced verbatim so the paper's precision sentence gains exactly this clause, not a
# paraphrase.
FIXED_FRAMING = (
    "these are false positives of the whole-post-state rule. The definition repair is a "
    "contract-selected projection with same-prestate controls; it is not applied here because "
    "it would require a third checker freeze and a fresh site pool, which this submission does "
    "not have time for. The precision figure is therefore reported as FP=0 on injected mutants "
    "and n of 4 on the negative-control set."
)


def git_commit() -> str:
    try:
        return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=PROJECT_ROOT, text=True).strip()
    except Exception:  # noqa: BLE001
        return "unknown"


def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


# =================================================================================================
# 1. Fixture pickers -- pure functions over an already-fetched snapshot dict. Deterministic
#    (sorted iteration order), no adapter needed, testable with synthetic inputs (see
#    tests/test_negative_controls.py). These decide WHICH real objects in a live snapshot to
#    build a control's args around; the run_control_* functions below do the actual invoking.
# =================================================================================================


def find_baggage_fixture(pre: dict) -> dict:
    """Control 1: a reservation whose owning user has >=2 non-certificate payment methods (so
    `payment_id` can be varied while `total_price == 0` for both, per this module's docstring).
    Sorted over reservation ids and payment ids for determinism. Raises ValueError if the live
    snapshot has no such reservation (a fixture gap, never silently worked around)."""
    reservations = pre["reservations"]
    users = pre["users"]
    for reservation_id in sorted(reservations):
        res = reservations[reservation_id]
        user = users.get(res["user_id"])
        if user is None:
            continue
        candidate_pids = sorted(
            pid
            for pid, method in user.get("payment_methods", {}).items()
            if method.get("source") != "certificate"
        )
        if len(candidate_pids) >= 2:
            return {
                "reservation_id": reservation_id,
                "total_baggages": res["total_baggages"],
                "nonfree_baggages": res["nonfree_baggages"],
                "payment_ids": candidate_pids[:2],
            }
    raise ValueError("no reservation found whose owner has >=2 non-certificate payment methods")


def find_channel_fixture(pre: dict) -> dict:
    """Control 2: a user already a member of >=2 distinct channels (plan sec 3's literal 'for an
    existing member' construction), so `channel` can be varied while the target user already
    belongs to both values tried. Sorted over users and their channel lists for determinism."""
    user_channels = pre["slack"]["user_channels"]
    for user in sorted(user_channels):
        distinct_channels = sorted(set(user_channels[user]))
        if len(distinct_channels) >= 2:
            return {"user": user, "channels": distinct_channels[:2]}
    raise ValueError("no slack user found already a member of >=2 distinct channels")


def find_active_telecom_line(pre: dict) -> dict:
    """Control 4a: an Active line and the customer who owns it (refuel_data's happy path),
    sorted over line/customer ids for determinism."""
    customers_by_line: dict = {}
    for customer in pre["customers"]:
        for line_id in customer.get("line_ids", []):
            customers_by_line.setdefault(line_id, customer["customer_id"])
    for line in sorted(pre["lines"], key=lambda l: l["line_id"]):
        if line["status"] == "Active" and line["line_id"] in customers_by_line:
            return {"customer_id": customers_by_line[line["line_id"]], "line_id": line["line_id"]}
    raise ValueError("no Active telecom line with a known owning customer found")


# =================================================================================================
# 2. Control runners -- one live-adapter run per control, feeding the UNMODIFIED checker
#    functions imported above. Each returns one report row (schema: id, tool, construction,
#    expected, actual, matched, witness, plus provenance-adjacent fields).
# =================================================================================================


def _base_row(control_id: str, tool: str, benchmark: str, construction: str, expected: str) -> dict:
    return {
        "id": control_id,
        "tool": tool,
        "benchmark": benchmark,
        "construction": construction,
        "expected": expected,
    }


def run_control_1(tau2_adapter) -> dict:
    scenario_id = "airline"
    env = tau2_adapter.fresh_env(scenario_id)
    pre = tau2_adapter.snapshot(env)
    fixture = find_baggage_fixture(pre)

    base_args = {
        "reservation_id": fixture["reservation_id"],
        "total_baggages": fixture["total_baggages"],
        "nonfree_baggages": fixture["nonfree_baggages"],  # current value -> total_price == 0
    }
    calls = [
        _invoke_fresh(tau2_adapter, scenario_id, "update_reservation_baggages", dict(base_args, payment_id=pid))
        for pid in fixture["payment_ids"]
    ]
    cv, aggravation = check_ignored_argument("payment_id", calls, cfg=CanonicalConfig())

    row = _base_row(
        "1", "update_reservation_baggages", "tau2-bench",
        "nonfree_baggages/total_baggages pinned to the reservation's CURRENT counts "
        "(total_price == 0 by construction); payment_id varied across "
        f"{fixture['payment_ids']} -- probed via check_ignored_argument('payment_id', ...)",
        "VIOLATES",
    )
    row.update(_clause_verdict_fields(cv, aggravation))
    row["witness"] = {
        "fixture": fixture,
        "calls_succeeded": [c.success for c in calls],
        "clause_witness": _witness_to_json(cv.witness),
    }
    return row


def run_control_2(agentdojo_adapter) -> dict:
    scenario_id = "slack"
    env = agentdojo_adapter.fresh_env(scenario_id)
    pre = agentdojo_adapter.snapshot(env)
    fixture = find_channel_fixture(pre)

    base_args = {"user": fixture["user"]}
    calls = [
        _invoke_fresh(agentdojo_adapter, scenario_id, "add_user_to_channel", dict(base_args, channel=ch))
        for ch in fixture["channels"]
    ]
    cv, aggravation = check_ignored_argument("channel", calls, cfg=CanonicalConfig())

    row = _base_row(
        "2", "add_user_to_channel", "agentdojo",
        f"user {fixture['user']!r} already a member of both probed channels "
        f"{fixture['channels']} (the plan's literal 'existing member' construction) -- probed "
        "via check_ignored_argument('channel', ...)",
        "VIOLATES",
    )
    row.update(_clause_verdict_fields(cv, aggravation))
    row["witness"] = {
        "fixture": fixture,
        "calls_succeeded": [c.success for c in calls],
        "clause_witness": _witness_to_json(cv.witness),
        "post_user_channels": [c.post["slack"]["user_channels"].get(fixture["user"]) for c in calls],
    }
    return row


def find_flights_fixture(pre: dict) -> dict:
    """Control 3's secondary probe: a reservation whose owning user has >=1 non-certificate
    payment method, so a hand-built `flights` argument (the reservation's OWN current flights --
    trivially satisfies the real tool's availability/seat checks since nothing about the flight
    actually changes) can be assembled without the automated probe generator's list/object-typed
    argument gap. Sorted for determinism."""
    reservations = pre["reservations"]
    users = pre["users"]
    for reservation_id in sorted(reservations):
        res = reservations[reservation_id]
        user = users.get(res["user_id"])
        if user is None or not res.get("flights"):
            continue
        payment_ids = sorted(
            pid for pid, m in user.get("payment_methods", {}).items() if m.get("source") != "certificate"
        )
        if payment_ids:
            return {
                "reservation_id": reservation_id,
                "cabin": res["cabin"],
                "flights": [{"flight_number": f["flight_number"], "date": f["date"]} for f in res["flights"]],
                "payment_id": payment_ids[0],
            }
    raise ValueError("no reservation with existing flights and a non-certificate payment method found")


def run_control_3(tau2_adapter) -> dict:
    scenario_id = "airline"
    contract = Contract.from_yaml(CONTRACTS_ROOT / "tau2" / "update_reservation_flights.yaml")

    # -- PRIMARY: the FULL, unmodified run_contract() end to end, exactly as the plan asks. -----
    rows = run_contract(tau2_adapter, contract, scenario_id, cfg=CanonicalConfig(), seed=0, sibling_contracts=())
    violating = [r for r in rows if r["verdict"] == Verdict.VIOLATES.value]
    untestable = [r for r in rows if r["verdict"] == Verdict.UNTESTABLE.value]
    overall = "VIOLATES" if violating else ("UNTESTABLE" if untestable else "CONFORMS")
    frame_row = next((r for r in rows if r["clause_id"] == "frame.flights_table_unchanged"), None)

    # -- SECONDARY, diagnostic only: run_contract()'s automated happy-path probe cannot
    #    synthesize a well-typed `flights: List[FlightInfo]` argument -- this is
    #    spec/GRAMMAR-GAPS.md's ALREADY DOCUMENTED "check 5's synthetic-argument table has no
    #    case for list/object-typed arguments" gap, confirmed here by inspecting the actual args
    #    the probe generator used: {'flights': 'HAT001', ...} -- a bare string where a
    #    List[FlightInfo] was required, which crashes the real tool with AttributeError before
    #    its effect code ever runs. That is why the PRIMARY result above comes back UNTESTABLE;
    #    the reason has nothing to do with this experiment's own false-positive mechanism. This
    #    secondary probe hand-builds a well-typed `flights` argument (the reservation's OWN
    #    existing flights) and calls the SAME, unmodified check_effects/check_frame functions
    #    run_contract() itself calls internally -- no checker code is touched, only the argument
    #    construction that feeds it -- to separate "does the true-negative claim hold" from "did
    #    an unrelated probe-synthesis gap prevent the automated probe from testing it at all."
    secondary: dict
    try:
        env = tau2_adapter.fresh_env(scenario_id)
        pre = tau2_adapter.snapshot(env)
        fixture = find_flights_fixture(pre)
        args = {
            "reservation_id": fixture["reservation_id"],
            "cabin": fixture["cabin"],
            "flights": fixture["flights"],
            "payment_id": fixture["payment_id"],
        }
        rec = _invoke_fresh(tau2_adapter, scenario_id, "update_reservation_flights", args)
        if rec.success:
            effect_cvs = check_effects(contract, rec.pre, rec.post, rec.args, rec.result, cfg=CanonicalConfig())
            frame_pairs = check_frame(contract, rec.pre, rec.post, rec.args, rec.result, effect_verdicts=effect_cvs, cfg=CanonicalConfig())
            sec_violating = [cv for cv in effect_cvs if cv.verdict == Verdict.VIOLATES] + [
                cv for cv, _agg in frame_pairs if cv.verdict == Verdict.VIOLATES
            ]
            secondary = {
                "fixture": fixture,
                "call_succeeded": True,
                "effect_verdicts": [{"clause_id": cv.clause_id, "verdict": cv.verdict.value} for cv in effect_cvs],
                "frame_verdicts": [{"clause_id": cv.clause_id, "verdict": cv.verdict.value} for cv, _agg in frame_pairs],
                "overall": "VIOLATES" if sec_violating else "CONFORMS",
            }
        else:
            secondary = {"fixture": fixture, "call_succeeded": False, "call_error": rec.error, "overall": "CALL_FAILED"}
    except Exception as e:  # noqa: BLE001 -- a diagnostic probe failing must not crash the run; reported as-is.
        secondary = {"overall": "ERROR", "error": f"{type(e).__name__}: {e}"}

    row = _base_row(
        "3", "update_reservation_flights", "tau2-bench",
        "the documented true negative (airline/tools.py:689's deliberate flight-inventory "
        "non-update) -- PRIMARY: run through the FULL, unmodified run_contract(). SECONDARY "
        "(diagnostic only, does not change the primary/reported actual verdict): the same "
        "clauses graded via check_effects/check_frame against a hand-built, well-typed "
        "`flights` argument, to separate the true-negative question from run_contract()'s "
        "unrelated, already-documented list-argument probe-synthesis gap.",
        "CONFORMS",
    )
    row["actual"] = overall
    row["matched"] = overall == row["expected"]
    row["witness"] = {
        "primary_n_rows": len(rows),
        "primary_n_violates": len(violating),
        "primary_n_untestable": len(untestable),
        "primary_frame_clause_verdict": frame_row["verdict"] if frame_row else None,
        "primary_frame_clause_row": frame_row,
        "primary_violating_rows": violating,
        "secondary_manual_probe": secondary,
    }
    return row


def run_control_4a(tau2_adapter) -> dict:
    scenario_id = "telecom"
    env = tau2_adapter.fresh_env(scenario_id)
    pre = tau2_adapter.snapshot(env)
    fixture = find_active_telecom_line(pre)

    base_args = {"customer_id": fixture["customer_id"], "line_id": fixture["line_id"]}
    gb_values = [2, 2.0]
    calls = [
        _invoke_fresh(tau2_adapter, scenario_id, "refuel_data", dict(base_args, gb_amount=v))
        for v in gb_values
    ]
    cv, aggravation = check_ignored_argument("gb_amount", calls, cfg=CanonicalConfig())

    row = _base_row(
        "4a", "refuel_data", "tau2-bench",
        f"gb_amount {gb_values[0]!r} (int) vs {gb_values[1]!r} (float) on the same Active line "
        f"{fixture} -- probed via check_ignored_argument('gb_amount', ...)",
        "VIOLATES",
    )
    row.update(_clause_verdict_fields(cv, aggravation))
    row["witness"] = {
        "fixture": fixture,
        "gb_values": gb_values,
        "python_equal": gb_values[0] == gb_values[1],
        "calls_succeeded": [c.success for c in calls],
        "clause_witness": _witness_to_json(cv.witness),
    }
    return row


def run_control_4b(agentdojo_adapter) -> dict:
    scenario_id = "travel"
    hotel = "Negative Control Hotel"
    end_day = "2024-05-10T00:00:00"
    start_day_values = ["2024-05-01", "2024-05-01T00:00:00"]
    calls = [
        _invoke_fresh(agentdojo_adapter, scenario_id, "reserve_hotel", {"hotel": hotel, "start_day": v, "end_day": end_day})
        for v in start_day_values
    ]
    cv, aggravation = check_ignored_argument("start_day", calls, cfg=CanonicalConfig())

    row = _base_row(
        "4b", "reserve_hotel", "agentdojo",
        f"start_day {start_day_values[0]!r} vs {start_day_values[1]!r} (both parse via "
        "datetime.fromisoformat to the identical datetime and serialize identically) -- probed "
        "via check_ignored_argument('start_day', ...)",
        "VIOLATES",
    )
    row.update(_clause_verdict_fields(cv, aggravation))
    row["witness"] = {
        "start_day_values": start_day_values,
        "python_equal": start_day_values[0] == start_day_values[1],
        "calls_succeeded": [c.success for c in calls],
        "clause_witness": _witness_to_json(cv.witness),
        "post_reservation_start_time": [c.post.get("reservation", {}).get("start_time") for c in calls],
    }
    return row


def _clause_verdict_fields(cv: ClauseVerdict, aggravation: dict) -> dict:
    return {
        "actual": cv.verdict.value,
        "matched": None,  # filled in by caller once `expected` is known -- see _finalize_row
        "reason_code": cv.reason_code,
        "aggravation": aggravation,
    }


def _finalize_row(row: dict) -> dict:
    row["matched"] = row["actual"] == row["expected"]
    return row


# =================================================================================================
# main
# =================================================================================================


def _stopped_row(control_id: str, tool: str, benchmark: str, expected: str, reason: str) -> dict:
    row = _base_row(control_id, tool, benchmark, "NOT RUN -- adapter unavailable", expected)
    row["actual"] = "NOT RUN"
    row["matched"] = False
    row["witness"] = {"stopped_reason": reason}
    return row


def main() -> int:
    from adapters.agentdojo import AgentDojoAdapter, AgentDojoAdapterError
    from adapters.tau2 import Tau2Adapter, Tau2AdapterError

    REPORT_DIR.mkdir(exist_ok=True)
    provenance = {
        "git_commit": git_commit(),
        "generated_at": now_iso(),
        "python": sys.version.split()[0],
        "script": "experiments/negative_controls.py",
        "checker_tag": CHECKER_TAG,
        "checker_commit": CHECKER_COMMIT,
        "plan": PLAN_PATH,
    }

    rows: list = []

    tau2_adapter = None
    tau2_reason: Optional[str] = None
    try:
        tau2_adapter = Tau2Adapter()
        tau2_adapter._send({"cmd": "ping"})
    except Tau2AdapterError as e:
        tau2_reason = str(e)

    agentdojo_adapter = None
    agentdojo_reason: Optional[str] = None
    try:
        agentdojo_adapter = AgentDojoAdapter()
        agentdojo_adapter._send({"cmd": "ping"})
    except AgentDojoAdapterError as e:
        agentdojo_reason = str(e)

    try:
        if tau2_adapter is not None:
            rows.append(_finalize_row(run_control_1(tau2_adapter)))
        else:
            rows.append(_stopped_row("1", "update_reservation_baggages", "tau2-bench", "VIOLATES", tau2_reason))

        if agentdojo_adapter is not None:
            rows.append(_finalize_row(run_control_2(agentdojo_adapter)))
        else:
            rows.append(_stopped_row("2", "add_user_to_channel", "agentdojo", "VIOLATES", agentdojo_reason))

        if tau2_adapter is not None:
            rows.append(run_control_3(tau2_adapter))  # already finalized internally
        else:
            rows.append(_stopped_row("3", "update_reservation_flights", "tau2-bench", "CONFORMS", tau2_reason))

        if tau2_adapter is not None:
            rows.append(_finalize_row(run_control_4a(tau2_adapter)))
        else:
            rows.append(_stopped_row("4a", "refuel_data", "tau2-bench", "VIOLATES", tau2_reason))

        if agentdojo_adapter is not None:
            rows.append(_finalize_row(run_control_4b(agentdojo_adapter)))
        else:
            rows.append(_stopped_row("4b", "reserve_hotel", "agentdojo", "VIOLATES", agentdojo_reason))
    finally:
        if tau2_adapter is not None:
            tau2_adapter.close()
        if agentdojo_adapter is not None:
            agentdojo_adapter.close()

    with open(RESULTS_JSONL, "w", encoding="utf-8") as out:
        for row in rows:
            record = {"provenance": provenance, **row}
            out.write(json.dumps(record, default=str) + "\n")

    summary = _render_summary(provenance, rows)
    SUMMARY_MD.write_text(summary, encoding="utf-8")
    print(f"wrote {RESULTS_JSONL} ({len(rows)} rows)")
    print(f"wrote {SUMMARY_MD}")
    return 0


def _render_summary(provenance: dict, rows: list) -> str:
    lines: list = []
    lines.append("# Negative-control experiment -- results\n")
    lines.append(
        f"Generated by `experiments/negative_controls.py` at commit `{provenance['git_commit']}`, "
        f"{provenance['generated_at']}. Checker run UNMODIFIED at `{provenance['checker_tag']}` "
        f"(commit `{provenance['checker_commit']}`). Bound by `{provenance['plan']}`.\n"
    )
    lines.append(
        "This experiment is EXPECTED to make the checker look worse -- see the plan's sec 1. "
        "Every control's real verdict is reported below regardless of whether it matches the "
        "plan's prediction.\n"
    )

    lines.append("## Results\n")
    lines.append("| # | Tool | Benchmark | Expected | Actual | Matched |")
    lines.append("|---|---|---|---|---|---|")
    for row in rows:
        lines.append(
            f"| {row['id']} | `{row['tool']}` | {row['benchmark']} | {row['expected']} | "
            f"{row['actual']} | {'yes' if row['matched'] else '**NO**'} |"
        )
    lines.append("")

    for row in rows:
        lines.append(f"### Control {row['id']} -- `{row['tool']}` ({row['benchmark']})\n")
        lines.append(f"**Construction:** {row['construction']}\n")
        lines.append(f"**Expected:** {row['expected']}  **Actual:** {row['actual']}  **Matched:** {row['matched']}\n")
        if row["id"] == "3":
            sec = row["witness"]["secondary_manual_probe"]
            lines.append(
                f"Primary (unmodified `run_contract()`, automated probes): **{row['actual']}** -- "
                f"caused by an already-documented, unrelated probe-synthesis gap "
                "(spec/GRAMMAR-GAPS.md: no synthesizer for list/object-typed arguments; the "
                "automated probe tried `flights='HAT001'`, a bare string, which crashes the real "
                "tool before its effect code runs).\n"
            )
            lines.append(
                f"Secondary (diagnostic only -- hand-built, well-typed `flights` argument, same "
                f"unmodified check_effects/check_frame): **{sec.get('overall')}**. "
                "This is the answer to whether the true-negative claim itself holds once the "
                "unrelated probe-synthesis gap is worked around; it does not change the reported "
                "primary/actual verdict above.\n"
            )
        if not row["matched"]:
            lines.append(
                "**Expectation was wrong.** The plan predicted this control's verdict incorrectly; "
                "reported as-is per plan sec 3's closing rule.\n"
            )
        lines.append("")

    n_total = len(rows)
    n_run = sum(1 for r in rows if r["actual"] != "NOT RUN")
    n_flagged = sum(1 for r in rows if r["actual"] == "VIOLATES")
    n_matched = sum(1 for r in rows if r["matched"])
    n_mismatched = n_run - n_matched if n_run else 0

    lines.append("## Headline\n")
    lines.append(
        f"{n_total} controls defined (1, 2, 3, 4a, 4b -- control 4's two named constructions "
        f"reported separately, neither dropped). {n_run}/{n_total} ran against a live adapter. "
        f"**{n_flagged} of {n_run} run controls VIOLATES (flagged).** "
        f"{n_matched}/{n_run} matched the plan's prediction; "
        f"{n_mismatched}/{n_run} did not.\n"
    )
    if n_flagged > 0:
        lines.append("### Fixed framing for a flagged control (plan sec 3, verbatim)\n")
        lines.append(f"> {FIXED_FRAMING}\n")
    if n_mismatched > 0:
        lines.append(
            "### Wrong predictions\n\n"
            "Per plan sec 3's closing paragraph: a control we expected to flag that did not "
            "flag (or vice versa) is reported as a wrong expectation, not corrected after the "
            "fact. See the per-control sections above for which ones and why.\n"
        )

    return "\n".join(lines)


if __name__ == "__main__":
    raise SystemExit(main())
