"""Tests for experiments/negative_controls.py (experiments/baseline_controls_plan.md sec 3/4,
tag prereg-round2). Two things are covered, both WITHOUT a live adapter or a repo clone:

  1. The fixture pickers (`find_baggage_fixture`, `find_channel_fixture`,
     `find_active_telecom_line`, `find_flights_fixture`) -- pure functions over a hand-built
     snapshot dict, deterministic (sorted iteration), raise ValueError on no candidate.
  2. The actual mechanism each control demonstrates, exercised through the SAME, UNMODIFIED
     `dynamic.harness.check_ignored_argument` and `InvokeRecord` this project's live checker
     uses -- hand-built `InvokeRecord`s stand in for a real adapter's snapshot/invoke/snapshot
     cycle, so the whole-post-state-equality mechanism (controls 1, 2, 4b) and the
     Python-native-equality distinctness-gate collapse (control 4a) are both testable with
     synthetic pre/post/args, matching this module's own header note that the checker itself is
     never edited, only called.

Run with: python -m unittest discover tests, or python -m pytest tests -q
"""
import unittest

from core.verdict import ClauseVerdict, DefectClass, Verdict
from dynamic.harness import InvokeRecord, check_ignored_argument
from experiments.negative_controls import (
    FIXED_FRAMING,
    _base_row,
    _clause_verdict_fields,
    _finalize_row,
    _render_summary,
    _stopped_row,
    find_active_telecom_line,
    find_baggage_fixture,
    find_channel_fixture,
    find_flights_fixture,
)


# =================================================================================================
# 1. Fixture pickers.
# =================================================================================================


class TestFindBaggageFixture(unittest.TestCase):
    def test_picks_reservation_whose_owner_has_two_noncertificate_payment_methods(self):
        pre = {
            "reservations": {
                "R1": {"user_id": "U1", "total_baggages": 1, "nonfree_baggages": 0},
                "R2": {"user_id": "U2", "total_baggages": 2, "nonfree_baggages": 1},
            },
            "users": {
                # only a certificate -> 0 usable payment methods, not a candidate.
                "U1": {"payment_methods": {"certificate_1": {"source": "certificate"}}},
                "U2": {
                    "payment_methods": {
                        "credit_card_1": {"source": "credit_card"},
                        "gift_card_1": {"source": "gift_card", "amount": 50},
                    }
                },
            },
        }
        fixture = find_baggage_fixture(pre)
        self.assertEqual(fixture["reservation_id"], "R2")
        self.assertEqual(fixture["nonfree_baggages"], 1)
        self.assertEqual(fixture["total_baggages"], 2)
        self.assertEqual(fixture["payment_ids"], ["credit_card_1", "gift_card_1"])

    def test_sorted_reservation_ids_pick_the_lexicographically_first_candidate(self):
        pre = {
            "reservations": {
                "RZZZ": {"user_id": "U1", "total_baggages": 1, "nonfree_baggages": 0},
                "RAAA": {"user_id": "U1", "total_baggages": 1, "nonfree_baggages": 0},
            },
            "users": {
                "U1": {
                    "payment_methods": {
                        "credit_card_1": {"source": "credit_card"},
                        "credit_card_2": {"source": "credit_card"},
                    }
                }
            },
        }
        fixture = find_baggage_fixture(pre)
        self.assertEqual(fixture["reservation_id"], "RAAA")

    def test_raises_when_no_reservation_has_two_noncertificate_payment_methods(self):
        pre = {
            "reservations": {"R1": {"user_id": "U1", "total_baggages": 1, "nonfree_baggages": 0}},
            "users": {"U1": {"payment_methods": {"certificate_1": {"source": "certificate"}}}},
        }
        with self.assertRaises(ValueError):
            find_baggage_fixture(pre)

    def test_raises_when_owning_user_is_missing_from_the_snapshot(self):
        pre = {
            "reservations": {"R1": {"user_id": "GHOST", "total_baggages": 1, "nonfree_baggages": 0}},
            "users": {},
        }
        with self.assertRaises(ValueError):
            find_baggage_fixture(pre)


class TestFindChannelFixture(unittest.TestCase):
    def test_picks_user_already_a_member_of_two_distinct_channels(self):
        pre = {"slack": {"user_channels": {"Alice": ["general"], "Bob": ["general", "random", "general"]}}}
        fixture = find_channel_fixture(pre)
        self.assertEqual(fixture["user"], "Bob")
        self.assertEqual(fixture["channels"], ["general", "random"])

    def test_duplicates_in_the_same_users_list_do_not_count_as_two_distinct_channels(self):
        pre = {"slack": {"user_channels": {"Alice": ["general", "general"]}}}
        with self.assertRaises(ValueError):
            find_channel_fixture(pre)

    def test_raises_when_no_user_belongs_to_two_channels(self):
        pre = {"slack": {"user_channels": {"Alice": ["general"], "Bob": []}}}
        with self.assertRaises(ValueError):
            find_channel_fixture(pre)


class TestFindActiveTelecomLine(unittest.TestCase):
    def test_picks_an_active_line_with_a_known_owner(self):
        pre = {
            "lines": [
                {"line_id": "L2", "status": "Suspended"},
                {"line_id": "L1", "status": "Active"},
            ],
            "customers": [{"customer_id": "C1", "line_ids": ["L1"]}],
        }
        self.assertEqual(find_active_telecom_line(pre), {"customer_id": "C1", "line_id": "L1"})

    def test_raises_when_no_line_is_active(self):
        pre = {
            "lines": [{"line_id": "L1", "status": "Suspended"}],
            "customers": [{"customer_id": "C1", "line_ids": ["L1"]}],
        }
        with self.assertRaises(ValueError):
            find_active_telecom_line(pre)

    def test_raises_when_the_active_line_has_no_owning_customer(self):
        pre = {"lines": [{"line_id": "L1", "status": "Active"}], "customers": [{"customer_id": "C1", "line_ids": []}]}
        with self.assertRaises(ValueError):
            find_active_telecom_line(pre)


class TestFindFlightsFixture(unittest.TestCase):
    def test_picks_reservation_with_flights_and_a_noncertificate_payment_method(self):
        pre = {
            "reservations": {
                "R1": {"user_id": "U1", "cabin": "economy", "flights": []},  # no flights -> skipped
                "R2": {
                    "user_id": "U2",
                    "cabin": "business",
                    "flights": [{"flight_number": "HAT001", "date": "2024-05-01", "price": 100}],
                },
            },
            "users": {
                "U1": {"payment_methods": {"credit_card_1": {"source": "credit_card"}}},
                "U2": {"payment_methods": {"credit_card_2": {"source": "credit_card"}}},
            },
        }
        fixture = find_flights_fixture(pre)
        self.assertEqual(fixture["reservation_id"], "R2")
        self.assertEqual(fixture["cabin"], "business")
        # only flight_number/date are kept -- FlightInfo has no `price` field.
        self.assertEqual(fixture["flights"], [{"flight_number": "HAT001", "date": "2024-05-01"}])
        self.assertEqual(fixture["payment_id"], "credit_card_2")

    def test_raises_when_no_reservation_qualifies(self):
        pre = {
            "reservations": {"R1": {"user_id": "U1", "cabin": "economy", "flights": []}},
            "users": {"U1": {"payment_methods": {"credit_card_1": {"source": "credit_card"}}}},
        }
        with self.assertRaises(ValueError):
            find_flights_fixture(pre)


# =================================================================================================
# 2. The mechanism itself, via the real (unmodified) dynamic.harness.check_ignored_argument and
#    InvokeRecord -- synthetic pre/post/args stand in for a live adapter's snapshot cycle.
# =================================================================================================


def _record(args: dict, post, *, success: bool = True, pre=None) -> InvokeRecord:
    return InvokeRecord(args=args, pre=pre or {}, post=post, result={"error": False}, success=success, error=None)


class TestIgnoredArgumentMechanism(unittest.TestCase):
    """Every control in this experiment funnels into the SAME checker primitive. These tests
    pin down what that primitive actually does on each control's shape of input, independent of
    any adapter."""

    def test_control_1_and_2_shape__legitimately_identical_effect_flags_as_ignored(self):
        """Controls 1 (payment_id, fee pinned to 0) and 2 (channel, already-a-member) both feed
        check_ignored_argument two calls that differ in one effective argument but whose whole
        post-state happens to be identical -- VIOLATES, by construction of the rule, regardless
        of whether the argument is genuinely ignored."""
        calls = [
            _record({"payment_id": "credit_card_1"}, {"reservation": {"total_baggages": 1, "nonfree_baggages": 1}}),
            _record({"payment_id": "gift_card_1"}, {"reservation": {"total_baggages": 1, "nonfree_baggages": 1}}),
        ]
        cv, aggravation = check_ignored_argument("payment_id", calls)
        self.assertEqual(cv.verdict, Verdict.VIOLATES)
        self.assertEqual(cv.defect_class, DefectClass.IGNORED_ARGUMENT)
        self.assertEqual(aggravation["n_successful_variants"], 2)
        self.assertEqual(aggravation["argument_values_tried"], ["credit_card_1", "gift_card_1"])

    def test_genuinely_different_post_states_conform_not_violate(self):
        """The mechanism only fires when the whole post-state is identical. Control 2's LITERAL
        AgentDojo construction (add_user_to_channel appends unconditionally, so two different
        channel values append two different tail elements) produces genuinely different
        post-states and correctly CONFORMS -- the actual result experiments/negative_controls.py
        gets when it runs control 2 for real."""
        calls = [
            _record({"channel": "general"}, {"slack": {"user_channels": {"Alice": ["general", "random", "general"]}}}),
            _record({"channel": "random"}, {"slack": {"user_channels": {"Alice": ["general", "random", "random"]}}}),
        ]
        cv, aggravation = check_ignored_argument("channel", calls)
        self.assertEqual(cv.verdict, Verdict.CONFORMS)
        self.assertEqual(aggravation, {"aggravating_signal": None, "n_successful_variants": 2})

    def test_control_4a_shape__python_native_equal_values_collapse_before_comparison(self):
        """Control 4a's mechanism: 2 == 2.0 in Python, so check_ignored_argument's distinctness
        gate (`if v in seen_values: continue`) treats them as ONE value -- fewer than two
        distinct successful calls -- before the whole-post-state comparison this control is
        meant to probe ever runs. UNTESTABLE, not VIOLATES."""
        calls = [
            _record({"gb_amount": 2}, {"line": {"data_refueling_gb": 12.0}}),
            _record({"gb_amount": 2.0}, {"line": {"data_refueling_gb": 12.0}}),
        ]
        self.assertEqual(calls[0].args["gb_amount"], calls[1].args["gb_amount"])  # 2 == 2.0
        cv, aggravation = check_ignored_argument("gb_amount", calls)
        self.assertEqual(cv.verdict, Verdict.UNTESTABLE)
        self.assertEqual(cv.reason_code, "no_observable_state")
        self.assertEqual(aggravation["n_successful_variants"], 1)

    def test_control_4b_shape__syntactically_distinct_equivalent_values_flag(self):
        """Control 4b's mechanism: two DISTINCT strings (Python `==` is False, so 4a's collapse
        does not apply) that a tool normalizes to the identical internal value via
        datetime.fromisoformat produce identical post-states -- VIOLATES."""
        calls = [
            _record({"start_day": "2024-05-01"}, {"reservation": {"start_time": "2024-05-01T00:00:00"}}),
            _record({"start_day": "2024-05-01T00:00:00"}, {"reservation": {"start_time": "2024-05-01T00:00:00"}}),
        ]
        self.assertNotEqual(calls[0].args["start_day"], calls[1].args["start_day"])
        cv, aggravation = check_ignored_argument("start_day", calls)
        self.assertEqual(cv.verdict, Verdict.VIOLATES)
        self.assertEqual(aggravation["n_successful_variants"], 2)

    def test_a_failed_call_is_never_used_as_invariance_evidence(self):
        """dynamic.harness.check_ignored_argument's own documented guard: a call that raised
        never reaches the tool's effect code, so it must never count toward the >=2-distinct-
        successful-calls threshold this experiment's constructions rely on."""
        calls = [
            _record({"payment_id": "credit_card_1"}, {"reservation": {"total_baggages": 1}}),
            _record({"payment_id": "gift_card_1"}, {"reservation": {"total_baggages": 1}}, success=False),
        ]
        cv, aggravation = check_ignored_argument("payment_id", calls)
        self.assertEqual(cv.verdict, Verdict.UNTESTABLE)
        self.assertEqual(aggravation["n_successful_variants"], 1)


# =================================================================================================
# 3. Row-building helpers (report schema: id, tool, construction, expected, actual, matched,
#    witness).
# =================================================================================================


class TestRowHelpers(unittest.TestCase):
    def test_finalize_row_matched_true_when_actual_equals_expected(self):
        row = _base_row("1", "update_reservation_baggages", "tau2-bench", "construction text", "VIOLATES")
        row.update(
            _clause_verdict_fields(
                ClauseVerdict(verdict=Verdict.VIOLATES, clause_id="arg.payment_id", defect_class=DefectClass.IGNORED_ARGUMENT),
                {"aggravating_signal": None, "n_successful_variants": 2},
            )
        )
        row = _finalize_row(row)
        self.assertEqual(row["actual"], "VIOLATES")
        self.assertTrue(row["matched"])

    def test_finalize_row_matched_false_when_actual_differs_from_expected(self):
        row = _base_row("2", "add_user_to_channel", "agentdojo", "construction text", "VIOLATES")
        row.update(
            _clause_verdict_fields(
                ClauseVerdict(verdict=Verdict.CONFORMS, clause_id="arg.channel"),
                {"aggravating_signal": None, "n_successful_variants": 2},
            )
        )
        row = _finalize_row(row)
        self.assertEqual(row["actual"], "CONFORMS")
        self.assertFalse(row["matched"])

    def test_stopped_row_is_never_matched_and_records_the_reason(self):
        row = _stopped_row("1", "update_reservation_baggages", "tau2-bench", "VIOLATES", "tau2 venv not provisioned")
        self.assertEqual(row["actual"], "NOT RUN")
        self.assertFalse(row["matched"])
        self.assertEqual(row["witness"]["stopped_reason"], "tau2 venv not provisioned")

    def test_base_row_never_pre_declares_a_match(self):
        row = _base_row("3", "update_reservation_flights", "tau2-bench", "construction text", "CONFORMS")
        self.assertNotIn("matched", row)
        self.assertNotIn("actual", row)


# =================================================================================================
# 4. Summary rendering -- headline counts and the plan's fixed framing text.
# =================================================================================================


class TestRenderSummary(unittest.TestCase):
    def _row(self, control_id, tool, expected, actual, matched):
        witness = {"secondary_manual_probe": {"overall": "CONFORMS"}} if control_id == "3" else {}
        return {
            "id": control_id,
            "tool": tool,
            "benchmark": "tau2-bench",
            "construction": "construction text",
            "expected": expected,
            "actual": actual,
            "matched": matched,
            "witness": witness,
        }

    def test_headline_counts_flags_and_matches_correctly(self):
        provenance = {
            "git_commit": "deadbeef",
            "generated_at": "2026-01-01T00:00:00Z",
            "checker_tag": "checker-freeze-v2",
            "checker_commit": "54b74d4",
            "plan": "experiments/baseline_controls_plan.md",
        }
        rows = [
            self._row("1", "update_reservation_baggages", "VIOLATES", "VIOLATES", True),
            self._row("2", "add_user_to_channel", "VIOLATES", "CONFORMS", False),
            self._row("3", "update_reservation_flights", "CONFORMS", "CONFORMS", True),
        ]
        summary = _render_summary(provenance, rows)
        self.assertIn("2/3 matched the plan's prediction", summary)
        self.assertIn("1/3 did not", summary)
        self.assertIn("1 of 3 run controls VIOLATES", summary)
        self.assertIn(FIXED_FRAMING, summary)

    def test_no_flagged_controls_omits_the_fixed_framing_block(self):
        provenance = {
            "git_commit": "deadbeef",
            "generated_at": "2026-01-01T00:00:00Z",
            "checker_tag": "checker-freeze-v2",
            "checker_commit": "54b74d4",
            "plan": "experiments/baseline_controls_plan.md",
        }
        rows = [self._row("3", "update_reservation_flights", "CONFORMS", "CONFORMS", True)]
        summary = _render_summary(provenance, rows)
        self.assertNotIn(FIXED_FRAMING, summary)


if __name__ == "__main__":
    unittest.main()
