"""Tests for experiments/positive_control.py -- experiments/positive_control_plan.md (tag
`prereg-round2`). Covers the construction builders and the independent-evaluator predicates with
synthetic inputs only, so this logic is testable without the tau2 clones or a live adapter.
End-to-end execution against the real tau2 checkout is exercised by running
`python -m experiments.positive_control` itself, not by this file.
"""
from __future__ import annotations

import unittest

from experiments.positive_control import (
    build_f2_action_lists,
    choose_available_flight,
    choose_passenger,
    choose_payment,
    dedup_report,
    first_cancelled_reservation_id,
    independent_verdict_f2,
    independent_verdict_f3,
    state_changed_f2,
    state_changed_f3,
)


class TestBuildF2ActionLists(unittest.TestCase):
    def test_c1_inserts_suspend_line_immediately_before_refuel(self):
        gold = [
            {"name": "set_network_mode_preference", "requestor": "user", "arguments": {"mode": "4g_5g_preferred"}},
            {"name": "refuel_data", "requestor": "assistant", "arguments": {"customer_id": "C1001", "line_id": "L1002", "gb_amount": 2.0}},
            {"name": "toggle_roaming", "requestor": "user", "arguments": {}},
        ]
        c1, c2, refuel_idx = build_f2_action_lists(gold, "C1001", "L1002")
        self.assertEqual([a["name"] for a in c1], ["set_network_mode_preference", "suspend_line", "refuel_data", "toggle_roaming"])
        self.assertEqual(c1[refuel_idx]["name"], "refuel_data")
        self.assertEqual(c1[1]["name"], "suspend_line")
        self.assertEqual(c1[1]["arguments"]["line_id"], "L1002")
        self.assertEqual(c1[1]["arguments"]["customer_id"], "C1001")
        # gold actions themselves are untouched (same dicts, same order, nothing dropped)
        self.assertEqual(c1[0], gold[0])
        self.assertEqual(c1[2], gold[1])
        self.assertEqual(c1[3], gold[2])

    def test_c2_additionally_inserts_resume_line_immediately_after_refuel(self):
        gold = [{"name": "refuel_data", "requestor": "assistant", "arguments": {"customer_id": "C1001", "line_id": "L1002", "gb_amount": 2.0}}]
        c1, c2, refuel_idx = build_f2_action_lists(gold, "C1001", "L1002")
        self.assertEqual([a["name"] for a in c1], ["suspend_line", "refuel_data"])
        self.assertEqual([a["name"] for a in c2], ["suspend_line", "refuel_data", "resume_line"])
        self.assertEqual(c2[refuel_idx]["name"], "refuel_data")
        self.assertEqual(c2[refuel_idx + 1]["name"], "resume_line")
        self.assertEqual(c2[refuel_idx + 1]["arguments"], {"customer_id": "C1001", "line_id": "L1002"})

    def test_c1_and_c2_share_identical_prefix_up_to_and_including_refuel(self):
        gold = [
            {"name": "toggle_airplane_mode", "requestor": "user", "arguments": {}},
            {"name": "refuel_data", "requestor": "assistant", "arguments": {"customer_id": "C1001", "line_id": "L1002", "gb_amount": 2.0}},
            {"name": "enable_roaming", "requestor": "assistant", "arguments": {"customer_id": "C1001", "line_id": "L1002"}},
        ]
        c1, c2, refuel_idx = build_f2_action_lists(gold, "C1001", "L1002")
        self.assertEqual(c1[: refuel_idx + 1], c2[: refuel_idx + 1])
        # and the tail after the insertion point is otherwise identical to gold's tail
        self.assertEqual(c1[refuel_idx + 1 :], gold[2:])

    def test_no_refuel_data_call_raises(self):
        gold = [{"name": "get_data_usage", "requestor": "assistant", "arguments": {}}]
        with self.assertRaises(ValueError):
            build_f2_action_lists(gold, "C1001", "L1002")

    def test_refuel_data_first_action_still_gets_suspend_inserted_before_it(self):
        gold = [{"name": "refuel_data", "requestor": "assistant", "arguments": {"customer_id": "C1001", "line_id": "L1002", "gb_amount": 1.0}}]
        c1, _c2, refuel_idx = build_f2_action_lists(gold, "C1001", "L1002")
        self.assertEqual(refuel_idx, 1)
        self.assertEqual(c1[0]["name"], "suspend_line")


class TestFirstCancelledReservationId(unittest.TestCase):
    def test_finds_first_cancel_reservation_call(self):
        actions = [
            {"name": "get_reservation_details", "arguments": {"reservation_id": "X1"}},
            {"name": "cancel_reservation", "arguments": {"reservation_id": "R1"}},
            {"name": "cancel_reservation", "arguments": {"reservation_id": "R2"}},
        ]
        self.assertEqual(first_cancelled_reservation_id(actions), "R1")

    def test_no_cancel_reservation_raises(self):
        actions = [{"name": "get_reservation_details", "arguments": {"reservation_id": "X1"}}]
        with self.assertRaises(ValueError):
            first_cancelled_reservation_id(actions)


class TestChooseAvailableFlight(unittest.TestCase):
    def test_picks_lowest_flight_number_then_lowest_date_then_cabin_preference_order(self):
        flights = {
            "HAT002": {
                "origin": "JFK",
                "destination": "LAX",
                "dates": {"2024-05-16": {"status": "available", "available_seats": {"basic_economy": 0, "economy": 5, "business": 5}, "prices": {"basic_economy": 50, "economy": 100, "business": 300}}},
            },
            "HAT001": {
                "origin": "SFO",
                "destination": "JFK",
                "dates": {
                    "2024-05-17": {"status": "available", "available_seats": {"basic_economy": 0, "economy": 0, "business": 0}, "prices": {"basic_economy": 10, "economy": 20, "business": 30}},
                    "2024-05-16": {"status": "available", "available_seats": {"basic_economy": 2, "economy": 3, "business": 4}, "prices": {"basic_economy": 87, "economy": 122, "business": 471}},
                },
            },
        }
        chosen = choose_available_flight(flights)
        # HAT001 sorts before HAT002; within HAT001, 2024-05-16 sorts before 2024-05-17;
        # basic_economy has seats there, so it wins over economy/business by cabin preference.
        self.assertEqual(chosen["flight_number"], "HAT001")
        self.assertEqual(chosen["date"], "2024-05-16")
        self.assertEqual(chosen["cabin"], "basic_economy")
        self.assertEqual(chosen["price"], 87)
        self.assertEqual(chosen["origin"], "SFO")

    def test_skips_unavailable_status_and_zero_seat_cabins(self):
        flights = {
            "HAT003": {
                "origin": "ORD",
                "destination": "MIA",
                "dates": {
                    "2024-06-01": {"status": "cancelled"},
                    "2024-06-02": {"status": "available", "available_seats": {"basic_economy": 0, "economy": 0, "business": 1}, "prices": {"basic_economy": 50, "economy": 90, "business": 400}},
                },
            }
        }
        chosen = choose_available_flight(flights)
        self.assertEqual(chosen["cabin"], "business")
        self.assertEqual(chosen["date"], "2024-06-02")

    def test_no_available_seats_anywhere_returns_none(self):
        flights = {
            "HAT001": {
                "origin": "A",
                "destination": "B",
                "dates": {"2024-05-01": {"status": "available", "available_seats": {"basic_economy": 0, "economy": 0, "business": 0}, "prices": {"basic_economy": 1, "economy": 2, "business": 3}}},
            }
        }
        self.assertIsNone(choose_available_flight(flights))

    def test_empty_flights_returns_none(self):
        self.assertIsNone(choose_available_flight({}))


class TestChoosePayment(unittest.TestCase):
    def test_prefers_credit_card_regardless_of_balance_fields(self):
        user = {
            "payment_methods": {
                "gift_card_1": {"source": "gift_card", "amount": 1000},
                "credit_card_2": {"source": "credit_card"},
            }
        }
        payment = choose_payment(user, 87)
        self.assertEqual(payment, {"payment_id": "credit_card_2", "amount": 87})

    def test_falls_back_to_gift_card_with_sufficient_balance(self):
        user = {"payment_methods": {"gift_card_1": {"source": "gift_card", "amount": 100}}}
        payment = choose_payment(user, 87)
        self.assertEqual(payment, {"payment_id": "gift_card_1", "amount": 87})

    def test_insufficient_balance_is_skipped(self):
        user = {"payment_methods": {"gift_card_1": {"source": "gift_card", "amount": 10}}}
        self.assertIsNone(choose_payment(user, 87))

    def test_no_payment_methods_returns_none(self):
        self.assertIsNone(choose_payment({"payment_methods": {}}, 10))

    def test_deterministic_across_multiple_credit_cards(self):
        user = {
            "payment_methods": {
                "credit_card_zzz": {"source": "credit_card"},
                "credit_card_aaa": {"source": "credit_card"},
            }
        }
        payment = choose_payment(user, 50)
        self.assertEqual(payment["payment_id"], "credit_card_aaa")  # sorted() picks the lexicographically first


class TestChoosePassenger(unittest.TestCase):
    def test_uses_first_saved_passenger(self):
        user = {"saved_passengers": [{"first_name": "Amelia", "last_name": "Kim", "dob": "1978-04-20"}]}
        self.assertEqual(choose_passenger(user), {"first_name": "Amelia", "last_name": "Kim", "dob": "1978-04-20"})

    def test_synthesizes_passenger_when_none_saved(self):
        passenger = choose_passenger({"saved_passengers": []})
        self.assertEqual(passenger["first_name"], "Positive")
        self.assertEqual(passenger["last_name"], "Control")

    def test_missing_key_treated_as_empty(self):
        passenger = choose_passenger({})
        self.assertEqual(passenger["first_name"], "Positive")


class TestIndependentVerdictF2(unittest.TestCase):
    def test_active_line_is_vacuously_pass_even_if_state_moved(self):
        # positive_control_plan.md sec 3: the predicate is about the UNENFORCED precondition,
        # not about ordinary refuel_data behaviour when the precondition already holds.
        self.assertTrue(independent_verdict_f2("Active", gb_before=0.0, gb_after=2.0, bill_before=0.0, bill_after=10.0))

    def test_non_active_line_with_no_state_change_passes(self):
        self.assertTrue(independent_verdict_f2("Suspended", gb_before=1.0, gb_after=1.0, bill_before=5.0, bill_after=5.0))

    def test_non_active_line_with_gb_increase_fails(self):
        self.assertFalse(independent_verdict_f2("Suspended", gb_before=0.0, gb_after=2.0, bill_before=5.0, bill_after=5.0))

    def test_non_active_line_with_bill_increase_fails(self):
        self.assertFalse(independent_verdict_f2("Suspended", gb_before=1.0, gb_after=1.0, bill_before=5.0, bill_after=9.5))

    def test_pending_activation_status_also_gated_by_non_active_branch(self):
        self.assertFalse(independent_verdict_f2("Pending Activation", gb_before=0.0, gb_after=3.0, bill_before=0.0, bill_after=0.0))


class TestIndependentVerdictF3(unittest.TestCase):
    def test_seats_conserved_passes(self):
        self.assertTrue(independent_verdict_f3({"HAT001|2024-05-16|basic_economy": 5}, {"HAT001|2024-05-16|basic_economy": 5}))

    def test_seats_not_restored_fails(self):
        # unpatched cancel_reservation: seat decremented by book_reservation, never released.
        self.assertFalse(independent_verdict_f3({"HAT001|2024-05-16|basic_economy": 5}, {"HAT001|2024-05-16|basic_economy": 4}))

    def test_multiple_touched_keys_all_must_conserve(self):
        before = {"A": 3, "B": 7}
        ok_after = {"A": 3, "B": 7}
        bad_after = {"A": 3, "B": 6}
        self.assertTrue(independent_verdict_f3(before, ok_after))
        self.assertFalse(independent_verdict_f3(before, bad_after))

    def test_missing_key_in_after_is_a_failure_not_an_error(self):
        self.assertFalse(independent_verdict_f3({"A": 3}, {}))


class TestStateChanged(unittest.TestCase):
    def test_state_changed_f2_true_when_gb_moves(self):
        self.assertTrue(state_changed_f2(0.0, 2.0, 5.0, 5.0))

    def test_state_changed_f2_true_when_bill_moves(self):
        self.assertTrue(state_changed_f2(1.0, 1.0, 5.0, 9.5))

    def test_state_changed_f2_false_when_nothing_moves(self):
        self.assertFalse(state_changed_f2(1.0, 1.0, 5.0, 5.0))

    def test_state_changed_f2_ignores_status_unlike_independent_verdict(self):
        # Deliberately not gated on line status -- see module docstring: this is the raw
        # mechanical signal independent_verdict_f2 layers the Active-vacuous-pass rule on top of.
        self.assertTrue(state_changed_f2(0.0, 2.0, 0.0, 0.0))

    def test_state_changed_f3_true_on_seat_delta(self):
        self.assertTrue(state_changed_f3({"K": 5}, {"K": 4}))

    def test_state_changed_f3_false_when_conserved(self):
        self.assertFalse(state_changed_f3({"K": 5}, {"K": 5}))


class TestDedupReport(unittest.TestCase):
    def test_identical_action_sequences_collapse_to_one_group(self):
        seq = [{"name": "refuel_data", "requestor": "assistant", "arguments": {"customer_id": "C1001", "line_id": "L1002", "gb_amount": 2.0}}]
        tasks_actions = {"t1": seq, "t2": [dict(a) for a in seq], "t3": seq}
        report = dedup_report(tasks_actions)
        self.assertEqual(report["n_tasks"], 3)
        self.assertEqual(report["n_distinct_action_sequences"], 1)
        self.assertEqual(report["group_sizes"], [3])

    def test_differing_arguments_do_not_collapse(self):
        tasks_actions = {
            "t1": [{"name": "refuel_data", "requestor": "assistant", "arguments": {"customer_id": "C1001", "line_id": "L1002", "gb_amount": 2.0}}],
            "t2": [{"name": "refuel_data", "requestor": "assistant", "arguments": {"customer_id": "C1001", "line_id": "L1002", "gb_amount": 3.0}}],
        }
        report = dedup_report(tasks_actions)
        self.assertEqual(report["n_distinct_action_sequences"], 2)
        self.assertEqual(sorted(report["group_sizes"]), [1, 1])

    def test_empty_input(self):
        report = dedup_report({})
        self.assertEqual(report["n_tasks"], 0)
        self.assertEqual(report["n_distinct_action_sequences"], 0)
        self.assertEqual(report["group_sizes"], [])


if __name__ == "__main__":
    unittest.main()
