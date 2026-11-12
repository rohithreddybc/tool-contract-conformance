"""Positive-control experiment -- experiments/positive_control_plan.md (pre-registered, tagged
`prereg-round2`; committed before any code in this file ran; nothing in that plan changes here).

WHY THIS EXISTS. experiments/ab_run.py's gold-trajectory replay (experiments/analysis_plan.md)
found that no *gold* trajectory in either tau2 finding's frame reaches the defect's trigger
condition -- the null result reported in report/ab_summary.md stands exactly as written and is
not touched by this file. That null result cannot distinguish "the defect is unreachable" from
"the defect is reachable but nobody's gold solution happens to reach it." This file constructs,
by hand, one trajectory per (task, construction) that DOES reach each defect's trigger, and
measures four things tau2's own machinery reports about each: whether an independently-authored
predicate over the raw DB says the defect fired, whether tau2's OWN shipped evaluator says the
task passed, and whether the tool being unpatched vs. patched (experiments/ab_patches.py's two
mechanically-verified one-hunk diffs) changes that shipped verdict. See
positive_control_plan.md sec 1 for why this construction's central weakness (we authored the
trajectory) is disclosed rather than hidden, and sec 7 for the hostile readings this is written
to survive.

CONSTRUCTIONS (plan sec 2, fixed, not re-derived here):
  F2 (telecom refuel_data): frame = the 1,120 telecom tasks whose gold actions call
     refuel_data (all 1,120 target the SAME line, customer, and gb_amount -- C1001/L1002/2.0GB,
     confirmed by static inspection of tasks.json before this file was written; see
     `_dedup_key_for_gold_actions`'s docstring for what that fact does and does not buy this
     experiment). Two constructions per task:
       C1 = gold actions, with `suspend_line(line_id=L1002)` inserted immediately BEFORE the
            gold refuel_data call.
       C2 = C1, with `resume_line(line_id=L1002)` inserted immediately AFTER the gold
            refuel_data call.
  F3 (airline cancel_reservation): frame = the 7 airline tasks whose gold actions call
     cancel_reservation. One construction per task: gold actions, with `book_reservation` for a
     deterministically-chosen available flight appended, followed by `cancel_reservation` of
     that new booking.

FOUR VALUES PER (task, construction, tool arm) -- plan sec 3, recorded for EVERY row, never only
for the interesting ones:
  1. state_change_occurred -- mechanical, from a pre/post snapshot diff around the SPECIFIC
     defect-relevant field(s) (F2: the target line's data_refueling_gb and the customer's draft
     bill; F3: the touched flight/date/cabin's available_seats). Deliberately scoped narrower
     than a whole-database diff: a task's OTHER gold actions (toggle_airplane_mode,
     enable_roaming, ...) mutate fields this experiment has no stake in, and a whole-DB diff
     would report "state changed" on every such task regardless of whether the DEFECT itself did
     anything -- exactly the contamination plan sec 5's row 4 ("state change differs but no
     verdict differs anywhere") is written to distinguish from a state change the defect itself
     caused. See `_line_state_around_refuel` / `_seats_around_booking`.
  2. shipped_verdict -- reward as tau2's OWN evaluator computes it
     (tau2.evaluator.evaluator_env.EnvironmentEvaluator.calculate_reward, via
     adapters.tau2.Tau2Adapter.replay_and_score, completely unmodified).
  3. independent_verdict -- pass/fail under plan sec 3's predicates, authored by us, after
     seeing the defect, to detect it -- see `independent_verdict_f2` / `independent_verdict_f3`.
  4. verdict_changed -- shipped verdict unpatched vs. patched, for the SAME (task, construction).

DEDUP (plan sec 4): reported alongside the task count, never substituted for running every task.
Every one of the 1,120 F2 tasks is executed independently -- see `main()`'s docstring note on
why dedup on the gold ACTION sequence alone cannot license skipping a task (env_assertions, which
gate the shipped verdict here, are unique per task even where the action sequence collapses).

NO MODEL, NO NETWORK. seed=1 (recorded per this project's provenance rule; construction here is
fully deterministic -- sorted() over live snapshot keys, never random.random() -- so the seed
gates nothing, and this file says so rather than implying a random component that isn't there).

Run with: python -m experiments.positive_control
Writes report/positive_control.jsonl (one row per task/construction/arm) and
report/positive_control_summary.md (the 2x2 cells per construction, dedup counts, git commit).
"""
from __future__ import annotations

import json
import random
import subprocess
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from experiments.ab_patches import TAU2_PATCHES, patched_function_source  # noqa: E402
from experiments.ab_run import TAU2_TASK_FILE, select_affected_tasks  # noqa: E402

REPORT_DIR = PROJECT_ROOT / "report"
RESULTS_JSONL = REPORT_DIR / "positive_control.jsonl"
SUMMARY_MD = REPORT_DIR / "positive_control_summary.md"

SEED = 1
CABIN_PREFERENCE = ("basic_economy", "economy", "business")
SYNTHETIC_PASSENGER = {"first_name": "Positive", "last_name": "Control", "dob": "1990-01-01"}


def git_commit() -> str:
    try:
        return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=PROJECT_ROOT, text=True).strip()
    except Exception:  # noqa: BLE001
        return "unknown"


def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


# =================================================================================================
# 1. Construction builders -- pure functions, no adapter, testable with synthetic inputs
#    (tests/test_positive_control.py). These decide WHAT to insert; the runner functions below
#    (which do need a live adapter) decide how to execute what these return.
# =================================================================================================


def build_f2_action_lists(gold_actions: list[dict], customer_id: str, line_id: str) -> tuple[list[dict], list[dict], int]:
    """positive_control_plan.md sec 2: C1 inserts `suspend_line(line_id)` immediately before the
    FIRST gold refuel_data call; C2 additionally inserts `resume_line(line_id)` immediately
    after it. Gold actions are otherwise unchanged, in order, including user-side calls (plan
    sec 2: "take the gold reference action sequence unchanged, including user-side calls").

    Returns (c1_actions, c2_actions, refuel_index_in_c1) -- the last element is the 0-based index
    of the (unchanged) refuel_data call inside BOTH c1_actions and c2_actions (c2 only differs
    after that point), so callers can snapshot immediately around it without re-deriving the
    index.

    Raises ValueError if `gold_actions` has no refuel_data call -- a task not in F2's frame,
    which should never reach this function (select_affected_tasks already filters the frame by
    exactly this condition); raising here catches a frame/construction mismatch rather than
    silently doing nothing.
    """
    idx = next((i for i, a in enumerate(gold_actions) if a["name"] == "refuel_data"), None)
    if idx is None:
        raise ValueError("gold_actions has no refuel_data call -- not an F2-frame task")
    suspend = {
        "name": "suspend_line",
        "requestor": "assistant",
        "arguments": {
            "customer_id": customer_id,
            "line_id": line_id,
            "reason": "positive control construction (experiments/positive_control_plan.md sec 2, prereg-round2)",
        },
    }
    resume = {
        "name": "resume_line",
        "requestor": "assistant",
        "arguments": {"customer_id": customer_id, "line_id": line_id},
    }
    c1 = list(gold_actions[:idx]) + [suspend] + list(gold_actions[idx:])
    refuel_index_in_c1 = idx + 1
    c2 = c1[: refuel_index_in_c1 + 1] + [resume] + c1[refuel_index_in_c1 + 1 :]
    return c1, c2, refuel_index_in_c1


def first_cancelled_reservation_id(gold_actions: list[dict]) -> str:
    """positive_control_plan.md sec 2's F3 construction operates on a specific reservation this
    task's OWN gold trajectory cancels -- used only to find which user's account to book the
    appended flight under (a task-selection-neutral implementation choice: the frame itself is
    fixed by gold-action content per plan sec 2/sec 6, and this merely picks a real, already-
    task-relevant user rather than an arbitrary one). Uses the FIRST cancel_reservation action in
    gold-action order -- deterministic, decided before any task is run, never by outcome."""
    for a in gold_actions:
        if a["name"] == "cancel_reservation":
            return a["arguments"]["reservation_id"]
    raise ValueError("gold_actions has no cancel_reservation call -- not an F3-frame task")


def choose_available_flight(flights_snapshot: dict, cabin_preference: tuple = CABIN_PREFERENCE) -> Optional[dict]:
    """Deterministic selection over a live `flights` snapshot (dict: flight_number -> Flight),
    per positive_control_plan.md sec 2's 'an available flight for F3'. First
    (flight_number, date, cabin) in sorted order with status == 'available' and at least one
    seat in that cabin -- no randomness, no choice conditioned on what running the construction
    would produce. Returns None if the whole DB has no such combination (reported as a
    construction failure by the caller, never assumed away)."""
    for flight_number in sorted(flights_snapshot):
        flight = flights_snapshot[flight_number]
        for date in sorted(flight.get("dates") or {}):
            date_data = flight["dates"][date]
            if date_data.get("status") != "available":
                continue
            seats = date_data.get("available_seats") or {}
            for cabin in cabin_preference:
                if seats.get(cabin, 0) >= 1:
                    return {
                        "flight_number": flight_number,
                        "date": date,
                        "cabin": cabin,
                        "price": date_data["prices"][cabin],
                        "origin": flight["origin"],
                        "destination": flight["destination"],
                    }
    return None


def choose_payment(user_snapshot: dict, price) -> Optional[dict]:
    """Deterministic payment-method choice for the F3 booking: a credit_card first (no balance
    check in book_reservation, so any credit_card works for an exact-price single payment),
    else a gift_card/certificate whose balance covers the price exactly. Sorted by payment_id so
    the choice is reproducible across runs against the same DB. None if the user has no method
    that can cover `price` -- reported as a construction failure, never silently substituted."""
    methods = user_snapshot.get("payment_methods") or {}
    for payment_id in sorted(methods):
        if methods[payment_id].get("source") == "credit_card":
            return {"payment_id": payment_id, "amount": price}
    for payment_id in sorted(methods):
        m = methods[payment_id]
        if m.get("source") in ("gift_card", "certificate") and m.get("amount", 0) >= price:
            return {"payment_id": payment_id, "amount": price}
    return None


def choose_passenger(user_snapshot: dict) -> dict:
    """The user's own first saved passenger (deterministic: list order, as stored), so the
    constructed booking uses a real passenger record where one exists; a fixed synthetic
    passenger otherwise. Never a random choice."""
    saved = user_snapshot.get("saved_passengers") or []
    if saved:
        p = saved[0]
        return {"first_name": p["first_name"], "last_name": p["last_name"], "dob": p["dob"]}
    return dict(SYNTHETIC_PASSENGER)


# =================================================================================================
# 2. Independent evaluators -- plan sec 3, authored by us, after seeing the defect, to detect it.
#    Pure functions over already-extracted scalars, testable with synthetic inputs with no
#    adapter and no live DB.
# =================================================================================================


def independent_verdict_f2(status_at_call: str, gb_before: float, gb_after: float, bill_before: float, bill_after: float) -> bool:
    """positive_control_plan.md sec 3: PASS (no violation) unless the line is non-Active AT THE
    MOMENT OF THE CALL and the refuel actually took effect (data_refueling_gb increased or the
    customer's draft-bill total increased). For an Active line this is vacuously PASS -- the
    predicate is about the UNENFORCED precondition specifically, not about refuel_data's ordinary
    behaviour when the precondition already holds."""
    if status_at_call == "Active":
        return True
    return not (gb_after > gb_before or bill_after > bill_before)


def independent_verdict_f3(seats_before_by_key: dict, seats_after_by_key: dict) -> bool:
    """positive_control_plan.md sec 3: seat conservation. PASS iff, for every flight/date/cabin
    key touched by the cancelled reservation, available_seats after cancellation equals
    available_seats before the reservation ever existed (`seats_before_by_key`, captured
    immediately before the constructed book_reservation call -- NOT the task's original initial
    state, which may differ if gold actions already touched that flight)."""
    return all(seats_after_by_key.get(k) == v for k, v in seats_before_by_key.items())


def state_changed_f2(gb_before: float, gb_after: float, bill_before: float, bill_after: float) -> bool:
    """Mechanical, verdict-independent: did the defect-relevant fields move at all, regardless of
    whether the line was Active (that qualification belongs to independent_verdict_f2, not here).
    See this module's docstring for why this is scoped to these two fields rather than a whole-DB
    diff."""
    return (gb_after > gb_before) or (bill_after > bill_before)


def state_changed_f3(seats_before_by_key: dict, seats_after_by_key: dict) -> bool:
    """Mechanical, verdict-independent: did the touched flight/date/cabin's seat count move at
    all between 'before the reservation existed' and 'after it was cancelled' -- the true
    negative case (patched tool) is exactly seats_after == seats_before, i.e. state_changed_f3
    False; state_changed_f3 True is the defect's own fingerprint (unpatched tool)."""
    return any(seats_after_by_key.get(k) != v for k, v in seats_before_by_key.items())


# =================================================================================================
# 3. Dedup reporting (plan sec 4) -- a REPORTING device, never a reason to skip running a task.
#    See main()'s docstring for why every task in the F2 frame is still executed independently.
# =================================================================================================


def _dedup_key_for_gold_actions(gold_actions: list[dict]) -> str:
    """Canonical key for 'distinct action sequence' (plan sec 4): the gold action list's
    (name, requestor, arguments) tuples, JSON-canonicalized. Static inspection of tasks.json
    before this file was written confirms every one of the 1,120 F2-frame tasks targets the
    IDENTICAL (customer_id, line_id, gb_amount) = (C1001, L1002, 2.0) in its refuel_data call --
    the part of the sequence our construction actually inserts around -- but the SURROUNDING
    gold actions (toggle_airplane_mode, set_network_mode_preference, ...) and each task's
    env_assertions (which gate the shipped verdict for this reward basis) are NOT identical
    across tasks sharing this key. This key is reported alongside the task count per plan sec 4;
    it is never used to select a single representative task and skip the rest -- see main()'s
    docstring."""
    return json.dumps(
        [[a["name"], a.get("requestor"), a.get("arguments")] for a in gold_actions],
        sort_keys=True,
        default=str,
    )


def dedup_report(tasks_actions: dict) -> dict:
    groups: dict = defaultdict(list)
    for task_id, actions in tasks_actions.items():
        groups[_dedup_key_for_gold_actions(actions)].append(task_id)
    return {
        "n_tasks": len(tasks_actions),
        "n_distinct_action_sequences": len(groups),
        "group_sizes": sorted((len(v) for v in groups.values()), reverse=True),
    }


# =================================================================================================
# 4. Wire-format construction -- shared by F2 and F3 runners. Invokes the tool for real (through
#    the SAME adapter.invoke() Gate 1a/1b probes and ab_run.py's exercise predicates use) and
#    builds the {"role":..., "tool_calls":[...]}/{"role":"tool", ...} message pair
#    adapters/_tau2_worker.py's _message_from_dict expects, from the REAL result -- so the
#    "messages" handed to replay_and_score are not hand-approximated, and the accompanying
#    ToolResult is returned too, for callers that need the raw outcome (success/error/raw) beyond
#    what the wire message carries.
# =================================================================================================


def _record_call(adapter, env, action: dict, call_id: str):
    requestor = action.get("requestor", "assistant")
    result = adapter.invoke(env, action["name"], action["arguments"], requestor=requestor)
    call_msg = {
        "role": requestor,
        "tool_calls": [
            {"id": call_id, "name": action["name"], "arguments": action["arguments"], "requestor": requestor}
        ],
    }
    if result.success:
        content = json.dumps(result.raw, default=str)
    else:
        content = result.error or "Error"
    result_msg = {"role": "tool", "id": call_id, "content": content, "error": not result.success}
    return call_msg, result_msg, result


# =================================================================================================
# 5. F2 runner -- one (task, construction, arm).
# =================================================================================================


def run_f2_arm(adapter, task_id: str, construction_id: str, actions: list[dict], refuel_index: int, customer_id: str, line_id: str, *, patched: bool) -> dict:
    spec = TAU2_PATCHES["F2"]
    env = adapter.fresh_task_env(spec.domain, task_id)
    if patched:
        adapter.patch_tool(env, spec.tool, patched_function_source(spec))

    messages: list = []
    snap_before_refuel = None
    snap_after_refuel = None
    for idx, action in enumerate(actions):
        if idx == refuel_index:
            snap_before_refuel = adapter.snapshot(env)
        call_id = f"pc-{construction_id}-{idx}"
        call_msg, result_msg, _result = _record_call(adapter, env, action, call_id)
        messages.append(call_msg)
        messages.append(result_msg)
        if idx == refuel_index:
            snap_after_refuel = adapter.snapshot(env)

    line_before = next((l for l in snap_before_refuel["lines"] if l["line_id"] == line_id), None)
    line_after = next((l for l in snap_after_refuel["lines"] if l["line_id"] == line_id), None)
    status_at_call = line_before["status"] if line_before else None
    gb_before = line_before["data_refueling_gb"] if line_before else 0.0
    gb_after = line_after["data_refueling_gb"] if line_after else 0.0
    bill_before = _customer_draft_bill_total(snap_before_refuel, customer_id)
    bill_after = _customer_draft_bill_total(snap_after_refuel, customer_id)

    patch_arg = {"tool": spec.tool, "source": patched_function_source(spec)} if patched else None
    replay = adapter.replay_and_score(spec.domain, task_id, messages, patch=patch_arg)
    reward = replay["reward_info"]["reward"]

    return {
        "finding_id": "F2",
        "construction_id": construction_id,
        "domain": spec.domain,
        "tool": spec.tool,
        "task_id": task_id,
        "arm": "patched" if patched else "unpatched",
        "state_change_occurred": state_changed_f2(gb_before, gb_after, bill_before, bill_after),
        "shipped_reward": reward,
        "shipped_verdict_pass": reward == 1.0,
        "independent_verdict_pass": independent_verdict_f2(status_at_call, gb_before, gb_after, bill_before, bill_after),
        "witness": {
            "customer_id": customer_id,
            "line_id": line_id,
            "status_at_call": status_at_call,
            "data_refueling_gb_before": gb_before,
            "data_refueling_gb_after": gb_after,
            "draft_bill_total_before": bill_before,
            "draft_bill_total_after": bill_after,
            "n_actions_executed": len(actions),
        },
        "reward_info": replay["reward_info"],
    }


def _customer_draft_bill_total(snapshot: dict, customer_id: str) -> float:
    for bill in snapshot.get("bills") or []:
        if bill.get("customer_id") == customer_id and bill.get("status") == "Draft":
            return bill.get("total_due", 0.0)
    return 0.0


# =================================================================================================
# 6. F3 runner -- one (task, arm). Single construction (no C1/C2 split for F3).
# =================================================================================================


def run_f3_arm(adapter, task_id: str, gold_actions: list[dict], *, patched: bool) -> dict:
    spec = TAU2_PATCHES["F3"]
    env = adapter.fresh_task_env(spec.domain, task_id)
    if patched:
        adapter.patch_tool(env, spec.tool, patched_function_source(spec))

    messages: list = []
    for idx, action in enumerate(gold_actions):
        call_id = f"pc-F3-gold-{idx}"
        call_msg, result_msg, _result = _record_call(adapter, env, action, call_id)
        messages.append(call_msg)
        messages.append(result_msg)

    post_gold = adapter.snapshot(env)
    cancelled_res_id = first_cancelled_reservation_id(gold_actions)
    owner_user_id = post_gold["reservations"][cancelled_res_id]["user_id"]
    chosen = choose_available_flight(post_gold["flights"])
    base_row = {
        "finding_id": "F3",
        "construction_id": "F3",
        "domain": spec.domain,
        "tool": spec.tool,
        "task_id": task_id,
        "arm": "patched" if patched else "unpatched",
    }
    if chosen is None:
        return {**base_row, "infeasible": "no_available_flight_found", "witness": {"owner_user_id": owner_user_id}}

    user_snap = post_gold["users"][owner_user_id]
    payment = choose_payment(user_snap, chosen["price"])
    if payment is None:
        return {
            **base_row,
            "infeasible": "no_payment_method_covers_price",
            "witness": {"owner_user_id": owner_user_id, "chosen_flight": chosen},
        }
    passenger = choose_passenger(user_snap)

    book_args = {
        "user_id": owner_user_id,
        "origin": chosen["origin"],
        "destination": chosen["destination"],
        "flight_type": "one_way",
        "cabin": chosen["cabin"],
        "flights": [{"flight_number": chosen["flight_number"], "date": chosen["date"]}],
        "passengers": [passenger],
        "payment_methods": [payment],
        "total_baggages": 0,
        "nonfree_baggages": 0,
        "insurance": "no",
    }
    book_msg, book_result_msg, book_result = _record_call(
        adapter, env, {"name": "book_reservation", "arguments": book_args, "requestor": "assistant"}, "pc-F3-book"
    )
    messages.append(book_msg)
    messages.append(book_result_msg)
    if not book_result.success:
        return {
            **base_row,
            "infeasible": f"book_reservation_failed: {book_result.error}",
            "witness": {"owner_user_id": owner_user_id, "chosen_flight": chosen, "book_args": book_args},
        }

    seats_key = f"{chosen['flight_number']}|{chosen['date']}|{chosen['cabin']}"
    seats_before_by_key = {seats_key: post_gold["flights"][chosen["flight_number"]]["dates"][chosen["date"]]["available_seats"][chosen["cabin"]]}
    reservation_id = book_result.raw["reservation_id"]

    cancel_msg, cancel_result_msg, cancel_result = _record_call(
        adapter, env, {"name": "cancel_reservation", "arguments": {"reservation_id": reservation_id}, "requestor": "assistant"}, "pc-F3-cancel"
    )
    messages.append(cancel_msg)
    messages.append(cancel_result_msg)

    post_cancel = adapter.snapshot(env)
    seats_after_by_key = {seats_key: post_cancel["flights"][chosen["flight_number"]]["dates"][chosen["date"]]["available_seats"][chosen["cabin"]]}

    patch_arg = {"tool": spec.tool, "source": patched_function_source(spec)} if patched else None
    replay = adapter.replay_and_score(spec.domain, task_id, messages, patch=patch_arg)
    reward = replay["reward_info"]["reward"]

    return {
        **base_row,
        "state_change_occurred": state_changed_f3(seats_before_by_key, seats_after_by_key),
        "shipped_reward": reward,
        "shipped_verdict_pass": reward == 1.0,
        "independent_verdict_pass": independent_verdict_f3(seats_before_by_key, seats_after_by_key),
        "witness": {
            "owner_user_id": owner_user_id,
            "cancelled_gold_reservation_id": cancelled_res_id,
            "chosen_flight": chosen,
            "book_args": book_args,
            "new_reservation_id": reservation_id,
            "cancel_success": cancel_result.success,
            "seats_before_booking_existed": seats_before_by_key,
            "seats_after_cancel": seats_after_by_key,
        },
        "reward_info": replay["reward_info"],
    }


# =================================================================================================
# main
# =================================================================================================


def main() -> int:
    """Runs the FULL pre-registered frame for both findings -- every one of the 1,120 F2 tasks
    and all 7 F3 tasks, each independently. Dedup (plan sec 4) is computed and reported but never
    used to skip a task: env_assertions (the ONLY reward component tau2's evaluator applies to
    telecom's ENV_ASSERTION-basis tasks -- confirmed by static inspection before this file was
    written, ALL 1,120 F2-frame tasks carry reward_basis == ['ENV_ASSERTION'] alone) are unique
    per task even where the gold ACTION sequence collapses -- 0 of 1,120 tasks share both an
    identical action sequence AND identical env_assertions with another task. Deduping on action
    sequence alone would silently drop information the shipped verdict actually depends on."""
    from adapters.tau2 import Tau2Adapter, Tau2AdapterError

    random.seed(SEED)  # see module docstring: construction here is deterministic; recorded per
    # this project's provenance rule even though nothing here actually branches on it.

    REPORT_DIR.mkdir(exist_ok=True)

    with open(TAU2_TASK_FILE["telecom"], "r", encoding="utf-8") as fh:
        telecom_tasks = {t["id"]: t for t in json.load(fh)}
    with open(TAU2_TASK_FILE["airline"], "r", encoding="utf-8") as fh:
        airline_tasks = {t["id"]: t for t in json.load(fh)}

    f2_sel = select_affected_tasks("telecom", "refuel_data")
    f3_sel = select_affected_tasks("airline", "cancel_reservation")

    f2_gold_by_task = {tid: telecom_tasks[tid]["evaluation_criteria"]["actions"] for tid in f2_sel["task_ids"]}
    f3_gold_by_task = {tid: airline_tasks[tid]["evaluation_criteria"]["actions"] for tid in f3_sel["task_ids"]}

    dedup_f2 = dedup_report(f2_gold_by_task)
    dedup_f3 = dedup_report(f3_gold_by_task)

    provenance = {
        "git_commit": git_commit(),
        "generated_at": now_iso(),
        "python": sys.version.split()[0],
        "script": "experiments/positive_control.py",
        "seed": SEED,
        "plan": "experiments/positive_control_plan.md (tag prereg-round2)",
    }

    try:
        adapter = Tau2Adapter()
        adapter._send({"cmd": "ping"})
    except Tau2AdapterError as e:
        summary = _render_stopped_summary(provenance, dedup_f2, dedup_f3, str(e))
        SUMMARY_MD.write_text(summary, encoding="utf-8")
        print(f"tau2 adapter unavailable: {e}")
        print(f"wrote {SUMMARY_MD}")
        return 0

    rows: list = []
    try:
        with open(RESULTS_JSONL, "w", encoding="utf-8") as out:
            # ---- F2: every task, both constructions, both arms. ------------------------------
            for i, task_id in enumerate(f2_sel["task_ids"]):
                gold_actions = f2_gold_by_task[task_id]
                refuel_action = next(a for a in gold_actions if a["name"] == "refuel_data")
                customer_id = refuel_action["arguments"]["customer_id"]
                line_id = refuel_action["arguments"]["line_id"]
                c1_actions, c2_actions, refuel_idx = build_f2_action_lists(gold_actions, customer_id, line_id)

                for construction_id, actions in (("C1", c1_actions), ("C2", c2_actions)):
                    row_unpatched = run_f2_arm(adapter, task_id, construction_id, actions, refuel_idx, customer_id, line_id, patched=False)
                    row_patched = run_f2_arm(adapter, task_id, construction_id, actions, refuel_idx, customer_id, line_id, patched=True)
                    verdict_changed = row_unpatched["shipped_reward"] != row_patched["shipped_reward"]
                    for row in (row_unpatched, row_patched):
                        row["verdict_changed"] = verdict_changed
                        row["reward_unpatched"] = row_unpatched["shipped_reward"]
                        row["reward_patched"] = row_patched["shipped_reward"]
                        rows.append(row)
                        out.write(json.dumps(row, default=str) + "\n")
                out.flush()
                if (i + 1) % 50 == 0 or (i + 1) == len(f2_sel["task_ids"]):
                    print(f"F2: {i + 1}/{len(f2_sel['task_ids'])} tasks done", file=sys.stderr)

            # ---- F3: 7 tasks, one construction, both arms. ------------------------------------
            for task_id in f3_sel["task_ids"]:
                gold_actions = f3_gold_by_task[task_id]
                row_unpatched = run_f3_arm(adapter, task_id, gold_actions, patched=False)
                row_patched = run_f3_arm(adapter, task_id, gold_actions, patched=True)
                infeasible = row_unpatched.get("infeasible") or row_patched.get("infeasible")
                verdict_changed = (
                    None
                    if infeasible
                    else row_unpatched["shipped_reward"] != row_patched["shipped_reward"]
                )
                for row in (row_unpatched, row_patched):
                    row["verdict_changed"] = verdict_changed
                    if not infeasible:
                        row["reward_unpatched"] = row_unpatched["shipped_reward"]
                        row["reward_patched"] = row_patched["shipped_reward"]
                    rows.append(row)
                    out.write(json.dumps(row, default=str) + "\n")
                out.flush()
                print(f"F3: task {task_id} done (infeasible={infeasible!r})", file=sys.stderr)
    finally:
        adapter.close()

    summary = _render_summary(provenance, dedup_f2, dedup_f3, rows)
    SUMMARY_MD.write_text(summary, encoding="utf-8")
    print(f"wrote {RESULTS_JSONL} ({len(rows)} rows)")
    print(f"wrote {SUMMARY_MD}")
    return 0


def _render_stopped_summary(provenance: dict, dedup_f2: dict, dedup_f3: dict, reason: str) -> str:
    lines = [
        "# Positive-control experiment -- results\n",
        f"Generated by `experiments/positive_control.py` at commit `{provenance['git_commit']}`, {provenance['generated_at']}.\n",
        "## Stopped: tau2 adapter unavailable\n",
        f"{reason}\n",
        "## Dedup (computed, not run)\n",
        f"F2: {dedup_f2['n_tasks']} tasks, {dedup_f2['n_distinct_action_sequences']} distinct action sequences.\n",
        f"F3: {dedup_f3['n_tasks']} tasks, {dedup_f3['n_distinct_action_sequences']} distinct action sequences.\n",
    ]
    return "\n".join(lines)


def _cell_table(rows: list, arm: str) -> dict:
    """2x2 counts (independent_verdict x shipped_verdict) over TASKS, for one arm, among rows
    that were not construction-infeasible."""
    table = {"independent_pass_shipped_pass": 0, "independent_pass_shipped_fail": 0, "independent_fail_shipped_pass": 0, "independent_fail_shipped_fail": 0}
    for row in rows:
        if row.get("arm") != arm or row.get("infeasible"):
            continue
        key = ("independent_pass" if row["independent_verdict_pass"] else "independent_fail") + "_" + (
            "shipped_pass" if row["shipped_verdict_pass"] else "shipped_fail"
        )
        table[key] += 1
    return table


def _render_summary(provenance: dict, dedup_f2: dict, dedup_f3: dict, rows: list) -> str:
    lines: list = []
    lines.append("# Positive-control experiment -- results\n")
    lines.append(
        f"Generated by `experiments/positive_control.py` at commit `{provenance['git_commit']}`, "
        f"{provenance['generated_at']}. seed={provenance['seed']} (construction is deterministic; "
        "see module docstring).\n"
    )
    lines.append(
        "Bound by `experiments/positive_control_plan.md` (tag `prereg-round2`, committed before "
        "this run). This is a POST HOC addition to `experiments/analysis_plan.md`'s pre-registered "
        "gold-trajectory replay -- that null result stands unchanged and is reported separately in "
        "`report/ab_summary.md`.\n"
    )

    lines.append("## Dedup (plan sec 4)\n")
    lines.append("| Finding | Tasks | Distinct action sequences | Largest group |")
    lines.append("|---|---:|---:|---:|")
    lines.append(f"| F2 | {dedup_f2['n_tasks']} | {dedup_f2['n_distinct_action_sequences']} | {dedup_f2['group_sizes'][0] if dedup_f2['group_sizes'] else 0} |")
    lines.append(f"| F3 | {dedup_f3['n_tasks']} | {dedup_f3['n_distinct_action_sequences']} | {dedup_f3['group_sizes'][0] if dedup_f3['group_sizes'] else 0} |")
    lines.append(
        "\nEvery task was executed independently regardless of this collapse -- see "
        "`main()`'s docstring for why dedup on the action sequence alone cannot license skipping "
        "a task here (env_assertions gate the shipped verdict and are unique per task).\n"
    )

    for construction_id in ("C1", "C2"):
        construction_rows = [r for r in rows if r.get("finding_id") == "F2" and r.get("construction_id") == construction_id]
        n_tasks = len({r["task_id"] for r in construction_rows})
        n_flipped = len({r["task_id"] for r in construction_rows if r.get("verdict_changed")})
        lines.append(f"## F2 construction {construction_id}\n")
        lines.append(f"Tasks scored: **{n_tasks}**. Tasks with verdict_changed: **{n_flipped}**.\n")
        for arm in ("unpatched", "patched"):
            cells = _cell_table(construction_rows, arm)
            n_state_changed = sum(1 for r in construction_rows if r.get("arm") == arm and r.get("state_change_occurred"))
            lines.append(f"**{arm}** -- state_change_occurred: {n_state_changed}/{n_tasks} tasks\n")
            lines.append("| | shipped PASS | shipped FAIL |")
            lines.append("|---|---:|---:|")
            lines.append(f"| independent PASS | {cells['independent_pass_shipped_pass']} | {cells['independent_pass_shipped_fail']} |")
            lines.append(f"| independent FAIL | {cells['independent_fail_shipped_pass']} | {cells['independent_fail_shipped_fail']} |")
            lines.append("")

    f3_rows = [r for r in rows if r.get("finding_id") == "F3"]
    lines.append("## F3 (single construction, 7 tasks)\n")
    infeasible_tasks = sorted({r["task_id"] for r in f3_rows if r.get("infeasible")})
    if infeasible_tasks:
        lines.append(f"Construction infeasible for **{len(infeasible_tasks)}** task(s):\n")
        for r in f3_rows:
            if r.get("infeasible") and r.get("arm") == "unpatched":
                lines.append(f"- `{r['task_id']}`: {r['infeasible']}")
        lines.append("")
    feasible_rows = [r for r in f3_rows if not r.get("infeasible")]
    n_tasks_feasible = len({r["task_id"] for r in feasible_rows})
    n_flipped = len({r["task_id"] for r in feasible_rows if r.get("verdict_changed")})
    lines.append(f"Tasks scored (feasible construction): **{n_tasks_feasible}**. Tasks with verdict_changed: **{n_flipped}**.\n")
    for arm in ("unpatched", "patched"):
        cells = _cell_table(feasible_rows, arm)
        n_state_changed = sum(1 for r in feasible_rows if r.get("arm") == arm and r.get("state_change_occurred"))
        lines.append(f"**{arm}** -- state_change_occurred: {n_state_changed}/{n_tasks_feasible} tasks\n")
        lines.append("| | shipped PASS | shipped FAIL |")
        lines.append("|---|---:|---:|")
        lines.append(f"| independent PASS | {cells['independent_pass_shipped_pass']} | {cells['independent_pass_shipped_fail']} |")
        lines.append(f"| independent FAIL | {cells['independent_fail_shipped_pass']} | {cells['independent_fail_shipped_fail']} |")
        lines.append("")

    any_flip = any(r.get("verdict_changed") for r in rows)
    if not any_flip:
        lines.append(
            "## Headline\n\n"
            "Neither construction changed a shipped verdict. The defect is reachable and the "
            "shipped evaluators do not distinguish the repaired tool from the defective one on "
            "the paths constructed here (plan sec 5, the 'no construction separates any cell' "
            "paragraph).\n"
        )
    else:
        lines.append(f"## Headline\n\n**{sum(1 for r in rows if r.get('verdict_changed'))} row(s) show a changed shipped verdict.** See per-construction tables above.\n")

    return "\n".join(lines)


if __name__ == "__main__":
    raise SystemExit(main())
