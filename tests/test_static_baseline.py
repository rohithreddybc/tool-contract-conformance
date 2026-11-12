"""Tests for experiments/static_baseline.py -- the D1 pre-registered static-scanner baseline
(experiments/baseline_controls_plan.md sec 2).

Two layers, matching tests/test_checks.py's own convention: synthetic scoring-rule tests that
never touch a real repo clone (fast, always run), and population/integration tests that read the
real spec/contracts/ tree and the pinned-commit clones (skipped if a clone is not present).

Run with: python -m pytest tests/test_static_baseline.py -q
"""
import unittest
from pathlib import Path

from experiments.static_baseline import (
    BLIND_PRIOR_CANDIDATE,
    BLIND_TOOLS,
    CONFIRMED_FINDINGS,
    HELDOUT_TOOLS,
    PINNED_POPULATION,
    PINNED_POPULATION_SIZE,
    ConfirmedSite,
    PopulationDriftError,
    bare_tool_name,
    load_population,
    score_flag,
)
from static_check.checks import CHECK_NAMES

REPO_ROOT = Path(__file__).resolve().parent.parent


def _site(tool="reserve_car_rental", check="unused_parameter", start=10, end=20, finding_id="F-TEST"):
    return ConfirmedSite(
        finding_id=finding_id,
        tool=tool,
        benchmark="agentdojo",
        check=check,
        line_start=start,
        line_end=end,
        defect_class="ignored_argument",
        note="synthetic",
    )


class TestBareToolName(unittest.TestCase):
    def test_strips_class_prefix(self):
        self.assertEqual(bare_tool_name("AirlineTools.cancel_reservation"), "cancel_reservation")

    def test_leaves_bare_function_name_alone(self):
        self.assertEqual(bare_tool_name("reserve_car_rental"), "reserve_car_rental")


class TestScoreFlagTruePositive(unittest.TestCase):
    def test_exact_line_match_is_true_positive(self):
        findings = [_site(start=15, end=15)]
        verdict, matched, reason = score_flag("reserve_car_rental", "unused_parameter", 15, 15, findings)
        self.assertEqual(verdict, "TP")
        self.assertEqual(matched, "F-TEST")
        self.assertIn("F-TEST", reason)

    def test_flag_range_overlapping_finding_range_is_true_positive(self):
        # unused_parameter / unpaired_state_write style: the finding's site is a whole function
        # body, the flag's own line only needs to fall inside it.
        findings = [_site(check="unused_parameter", start=340, end=486)]
        verdict, matched, _ = score_flag("reserve_car_rental", "unused_parameter", 345, 345, findings)
        self.assertEqual(verdict, "TP")
        self.assertEqual(matched, "F-TEST")

    def test_boundary_touching_lines_count_as_overlap(self):
        findings = [_site(start=100, end=110)]
        verdict, _, _ = score_flag("reserve_car_rental", "unused_parameter", 110, 120, findings)
        self.assertEqual(verdict, "TP")


class TestScoreFlagFalsePositiveWrongSite(unittest.TestCase):
    """The case the task calls out explicitly: right tool, wrong site -- must score as a false
    positive, never partial credit."""

    def test_right_tool_same_check_wrong_line_is_false_positive(self):
        findings = [_site(tool="refuel_data", check="dead_guard", start=629, end=630)]
        verdict, matched, reason = score_flag("refuel_data", "dead_guard", 700, 700, findings)
        self.assertEqual(verdict, "FP")
        self.assertIsNone(matched)
        self.assertIn("wrong site", reason)

    def test_adjacent_non_overlapping_range_is_false_positive(self):
        findings = [_site(start=100, end=110)]
        verdict, matched, _ = score_flag("reserve_car_rental", "unused_parameter", 111, 111, findings)
        self.assertEqual(verdict, "FP")
        self.assertIsNone(matched)

    def test_right_tool_wrong_check_inside_the_same_wide_site_is_false_positive(self):
        """Regression test for the exact bug this scorer must not have: a function-level finding
        (unused_parameter, scored against a whole function body) must not "swallow" an unrelated
        flag from a DIFFERENT check that happens to land inside the same line range. This is the
        real venmo_social case: Finding 7 is unused_parameter on `sort_by` at 340-486; a
        truthiness_guard flag on the unrelated parameter `like` at line 435 is inside that range
        but is not Finding 7, and must not be credited as one."""
        findings = [_site(tool="venmo_social", check="unused_parameter", start=340, end=486, finding_id="Finding 7")]
        verdict, matched, reason = score_flag("venmo_social", "truthiness_guard", 435, 435, findings)
        self.assertEqual(verdict, "FP")
        self.assertIsNone(matched)
        self.assertIn("venmo_social", reason)

    def test_no_partial_credit_field_on_a_wrong_site_flag(self):
        # There is no "partial credit" verdict anywhere in the API -- only TP or FP.
        findings = [_site(start=1, end=1)]
        verdict, _, _ = score_flag("reserve_car_rental", "unused_parameter", 999, 999, findings)
        self.assertIn(verdict, ("TP", "FP"))
        self.assertEqual(verdict, "FP")


class TestScoreFlagFalsePositiveNoFinding(unittest.TestCase):
    def test_tool_with_no_confirmed_finding_at_all_is_false_positive(self):
        verdict, matched, reason = score_flag("some_unaudited_helper", "unused_parameter", 1, 5, [])
        self.assertEqual(verdict, "FP")
        self.assertIsNone(matched)
        self.assertIn("no confirmed finding", reason)

    def test_tool_with_findings_only_under_a_different_name_is_false_positive(self):
        findings = [_site(tool="reserve_hotel", start=1, end=5)]
        verdict, matched, reason = score_flag("reserve_car_rental", "unused_parameter", 1, 5, findings)
        self.assertEqual(verdict, "FP")
        self.assertIsNone(matched)
        self.assertIn("no confirmed finding", reason)


class TestScoreFlagBenchmarkScoping(unittest.TestCase):
    """bare_tool_name strips the class, so a flag's tool name alone does not identify a
    benchmark: tau2 defines `transfer_to_human_agents` in three domains, and nothing stops a
    future contract in another benchmark sharing a name with a confirmed tau2 site. A flag on a
    same-named tool in a different benchmark must not inherit that site's true positive."""

    def test_same_tool_name_in_another_benchmark_is_not_credited(self):
        findings = [
            ConfirmedSite(
                finding_id="Finding 3", tool="cancel_reservation", benchmark="tau2-bench",
                check="unpaired_state_write", line_start=338, line_end=368,
                defect_class="partial_effect", note="synthetic",
            )
        ]
        verdict, matched, reason = score_flag(
            "cancel_reservation", "unpaired_state_write", 339, 339, findings, benchmark="agentdojo"
        )
        self.assertEqual(verdict, "FP")
        self.assertIsNone(matched)
        self.assertIn("no confirmed finding", reason)

    def test_matching_benchmark_still_scores_true_positive(self):
        findings = [
            ConfirmedSite(
                finding_id="Finding 3", tool="cancel_reservation", benchmark="tau2-bench",
                check="unpaired_state_write", line_start=338, line_end=368,
                defect_class="partial_effect", note="synthetic",
            )
        ]
        verdict, matched, _ = score_flag(
            "cancel_reservation", "unpaired_state_write", 339, 339, findings, benchmark="tau2-bench"
        )
        self.assertEqual(verdict, "TP")
        self.assertEqual(matched, "Finding 3")

    def test_no_benchmark_given_keeps_name_only_matching(self):
        findings = [_site(start=10, end=20)]
        verdict, matched, _ = score_flag("reserve_car_rental", "unused_parameter", 12, 12, findings)
        self.assertEqual(verdict, "TP")
        self.assertEqual(matched, "F-TEST")


class TestScoreFlagMultipleSitesOnOneTool(unittest.TestCase):
    """update_scheduled_transaction's real shape: several confirmed sites on one tool, each with
    its own check and line."""

    def setUp(self):
        self.findings = [
            _site(tool="update_scheduled_transaction", check="truthiness_guard", start=144, end=144, finding_id="F5-recurring"),
            _site(tool="update_scheduled_transaction", check="truthiness_guard", start=136, end=136, finding_id="F5-recipient"),
            _site(tool="update_scheduled_transaction", check="constant_success_return", start=149, end=151, finding_id="F5-phantom"),
        ]

    def test_matches_the_right_one_of_several_sites(self):
        verdict, matched, _ = score_flag("update_scheduled_transaction", "truthiness_guard", 144, 144, self.findings)
        self.assertEqual(verdict, "TP")
        self.assertEqual(matched, "F5-recurring")

    def test_a_site_with_no_matching_flag_is_simply_not_matched(self):
        # constant_success_return never fires because check_constant_success_return does not
        # treat an f-string-bearing dict as a pure literal -- this is exercised for real in
        # test_confirmed_findings_are_internally_consistent below via the real scanner run.
        verdict, matched, _ = score_flag("update_scheduled_transaction", "truthiness_guard", 999, 999, self.findings)
        self.assertEqual(verdict, "FP")
        self.assertIsNone(matched)


class TestConfirmedFindingsTable(unittest.TestCase):
    """Sanity checks on the hand-transcribed ground truth itself, not on the scorer."""

    def test_every_check_name_is_a_real_check(self):
        for c in CONFIRMED_FINDINGS:
            self.assertIn(c.check, CHECK_NAMES, f"{c.finding_id} names an unknown check {c.check!r}")

    def test_every_site_range_is_well_formed(self):
        for c in CONFIRMED_FINDINGS:
            self.assertLessEqual(c.line_start, c.line_end, c.finding_id)

    def test_no_duplicate_finding_ids(self):
        ids = [c.finding_id for c in CONFIRMED_FINDINGS]
        self.assertEqual(len(ids), len(set(ids)), "duplicate finding_id in CONFIRMED_FINDINGS")

    def test_medagentbench_findings_1_and_4_are_absent(self):
        # Finding 1 is structurally unreachable (no per-tool function boundary); Finding 4 is an
        # evaluator-layer property, not a mutating-tool defect. Neither belongs in a table of
        # sites a per-function AST scanner could ever be scored against.
        for c in CONFIRMED_FINDINGS:
            self.assertNotEqual(c.benchmark, "medagentbench")

    def test_finding_3_carries_no_reset_leak_entry(self):
        # FINDINGS-VERIFIED.md withdrew the Reset Leak label from Finding 3 on 2026-08-21.
        for c in CONFIRMED_FINDINGS:
            self.assertNotEqual(c.defect_class, "reset_leak")


@unittest.skipUnless(
    (REPO_ROOT / "spec" / "contracts" / "tau2").exists(),
    "spec/contracts/tau2 not present",
)
class TestLoadPopulation(unittest.TestCase):
    """These read the real spec/contracts/ tree -- exactly what static_baseline.py itself
    derives its population from -- so a change to the contract set is caught here too, not
    only as a stderr warning at run time."""

    def setUp(self):
        self.population = load_population()

    def test_population_size_is_the_pinned_49(self):
        # baseline_controls_plan.md sec 2: the audited mutating tools (31 with a per-tool function
        # boundary) plus the 6 tools heldout_audit_plan.md sec 2 added plus the 12 its dated
        # addendum added (2026-09-16, re-pinned 37 -> 49). Pinned, not globbed: a new contract
        # must fail load_population (test below), never grow this number silently.
        self.assertEqual(PINNED_POPULATION_SIZE, 49)
        self.assertEqual(len(self.population), PINNED_POPULATION_SIZE)

    def test_per_benchmark_counts_match_the_pin(self):
        counts = {}
        for e in self.population:
            counts[e.benchmark] = counts.get(e.benchmark, 0) + 1
        self.assertEqual(counts.get("tau2-bench"), 19)
        self.assertEqual(counts.get("agentdojo"), 25)  # 7 at the freeze + 6 held-out + 12 blind
        self.assertEqual(counts.get("mm-toolsandbox"), 5)
        self.assertEqual({b: len(t) for b, t in PINNED_POPULATION.items()}, counts)

    def test_blind_tools_are_in_the_pin_and_are_exactly_the_addendum_s_twelve(self):
        # heldout_audit_plan.md addendum "the remaining twelve", verbatim table: web.py
        # post_webpage; travel_booking_client.py reserve_restaurant; calendar_client.py
        # create/cancel/reschedule_calendar_event, add_calendar_event_participants;
        # cloud_drive_client.py delete_file, share_file, append_to_file; email_client.py
        # send_email, delete_email, get_unread_emails.
        self.assertEqual(
            BLIND_TOOLS,
            {
                "post_webpage", "reserve_restaurant",
                "create_calendar_event", "cancel_calendar_event", "reschedule_calendar_event",
                "add_calendar_event_participants",
                "delete_file", "share_file", "append_to_file",
                "send_email", "delete_email", "get_unread_emails",
            },
        )
        self.assertEqual(len(BLIND_TOOLS), 12)
        self.assertTrue(BLIND_TOOLS <= set(PINNED_POPULATION["agentdojo"]))
        self.assertIn(BLIND_PRIOR_CANDIDATE, BLIND_TOOLS)
        self.assertEqual(BLIND_TOOLS & HELDOUT_TOOLS, set())
        self.assertEqual(len(BLIND_TOOLS | HELDOUT_TOOLS), 18)

    def test_heldout_tools_are_in_the_pin_and_are_exactly_the_plan_s_six(self):
        # heldout_audit_plan.md sec 2, verbatim: Banking schedule_transaction, update_password,
        # update_user_info; Slack send_direct_message, send_channel_message,
        # remove_user_from_slack.
        self.assertEqual(
            HELDOUT_TOOLS,
            {
                "schedule_transaction", "update_password", "update_user_info",
                "send_direct_message", "send_channel_message", "remove_user_from_slack",
            },
        )
        self.assertTrue(HELDOUT_TOOLS <= set(PINNED_POPULATION["agentdojo"]))

    def test_a_contract_outside_the_pin_raises_instead_of_growing_the_population(self):
        import experiments.static_baseline as sb

        original = sb.PINNED_POPULATION
        shrunk = dict(original)
        shrunk["agentdojo"] = tuple(t for t in original["agentdojo"] if t != "update_user_info")
        sb.PINNED_POPULATION = shrunk
        try:
            with self.assertRaises(PopulationDriftError) as ctx:
                load_population()
            self.assertIn("update_user_info", str(ctx.exception))
        finally:
            sb.PINNED_POPULATION = original

    def test_no_toy_or_synth_entries_leak_in(self):
        for e in self.population:
            self.assertNotEqual(e.benchmark, "toy")

    def test_no_duplicate_tool_names_within_a_benchmark(self):
        seen = {}
        for e in self.population:
            key = (e.benchmark, e.tool)
            self.assertNotIn(key, seen, f"duplicate contract for {key}")
            seen[key] = True

    def test_every_confirmed_finding_tool_is_in_the_scanned_population(self):
        # Every CONFIRMED_FINDINGS entry must name a tool this run actually scans -- otherwise
        # it could never be reached regardless of the checker's power, which would silently
        # inflate the "missed" count for a population reason, not a checker-power reason.
        population_tools = {e.tool for e in self.population}
        for c in CONFIRMED_FINDINGS:
            self.assertIn(c.tool, population_tools, f"{c.finding_id} names '{c.tool}', not in population")


@unittest.skipUnless(
    (REPO_ROOT / ".tau2-src-c3398666").exists()
    and (REPO_ROOT / "repos" / "agentdojo").exists()
    and (REPO_ROOT / "repos" / "mmtoolsandbox").exists(),
    "pinned-commit source clones not present",
)
class TestEndToEndAgainstRealSources(unittest.TestCase):
    """Runs the real scanner over the real population and checks the acceptance-level claims
    this task must report: no findings.jsonl fabrication, no re-tuning after seeing results --
    this test only asserts what tests/test_checks.py's own acceptance tests already establish
    per-check, restated here as a check on the scored OUTPUT of this script rather than on
    checks.py directly."""

    @classmethod
    def setUpClass(cls):
        from experiments.static_baseline import run_scanner

        cls.population = load_population()
        cls.rows = run_scanner(cls.population)
        cls.flags = [r for r in cls.rows if r["kind"] == "flag"]

    def test_finding_2_is_a_true_positive(self):
        hits = [r for r in self.flags if r["matched_finding_id"] == "Finding 2"]
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0]["verdict"], "TP")

    def test_finding_5_phantom_return_is_a_miss_not_a_hit(self):
        # Pre-registered expectation from this module's own docstring: check_constant_success_
        # return cannot see an f-string inside a dict as a literal, so this site must never
        # appear as a TP no matter how the scanner is invoked.
        hits = [r for r in self.flags if r["matched_finding_id"] == "Finding 5 (phantom return)"]
        self.assertEqual(hits, [])

    def test_venmo_social_like_flags_score_as_wrong_site_false_positives(self):
        like_flags = [
            r
            for r in self.flags
            if r["tool"] == "venmo_social" and r["check"] == "truthiness_guard"
        ]
        self.assertTrue(like_flags, "expected the venmo_social truthiness_guard flags on 'like' to exist")
        for r in like_flags:
            self.assertEqual(r["verdict"], "FP")
            self.assertIn("wrong", r["reason"])

    def test_no_flag_is_silently_dropped(self):
        # Every flag the checker raised over the scanned files must appear with a verdict --
        # baseline_controls_plan.md sec 2's "no flag may be discarded as untriaged".
        for r in self.flags:
            self.assertIn(r["verdict"], ("TP", "FP"))
            self.assertIn(r["in_population"], (True, False))

    def test_out_of_population_flags_are_exactly_the_uncontracted_file_neighbours(self):
        # The whole-file score differs from the in-population score by these nine flags on seven
        # functions and nothing else: none has a contract, all share a file with a pinned tool,
        # and every one scores as a false positive under the rule. This is the gap the summary
        # reports beside the headline rather than folding in. The three web.py rows arrived with
        # the blind twelve (post_webpage is pinned; get_webpage and download_file are not).
        out = sorted((r["benchmark"], r["tool"]) for r in self.flags if not r["in_population"])
        self.assertEqual(
            out,
            [
                ("agentdojo", "download_file"),
                ("agentdojo", "download_file"),
                ("agentdojo", "get_webpage"),
                ("mm-toolsandbox", "set_boolean_settings"),
                ("mm-toolsandbox", "set_low_battery_mode_status"),
                ("tau2-bench", "suspend_line_for_overdue_bill"),
                ("tau2-bench", "transfer_to_human_agents"),
                ("tau2-bench", "transfer_to_human_agents"),
                ("tau2-bench", "transfer_to_human_agents"),
            ],
        )
        for r in self.flags:
            if not r["in_population"]:
                self.assertEqual(r["verdict"], "FP")

    def test_blind_twelve_add_no_in_population_flag(self):
        # Re-pin note in the module docstring: the scanner raises nothing on any of the twelve,
        # so the in-population score is the same 23 / 14 / 9 it was over 37 tools. Asserted so
        # that a scanner change which starts flagging one of them is noticed, not absorbed.
        rows = [r for r in self.flags if r["in_population"] and r["tool"] in BLIND_TOOLS]
        self.assertEqual(rows, [])
        in_pop = [r for r in self.flags if r["in_population"]]
        self.assertEqual(len(in_pop), 23)
        self.assertEqual(sum(1 for r in in_pop if r["verdict"] == "TP"), 14)

    def test_both_blind_twelve_confirmed_sites_are_misses(self):
        # cancel_calendar_event (checker VIOLATES + source read) and add_calendar_event_
        # participants (source read only; checker UNTESTABLE) are confirmed sites the scanner
        # cannot structurally reach (docstring). They count in the denominator, 14 of 17, and
        # never as a hit; leaving them out would have been the flattering choice.
        blind_ids = {c.finding_id for c in CONFIRMED_FINDINGS if c.tool in BLIND_TOOLS}
        self.assertEqual(len(blind_ids), 2)
        reached = {r["matched_finding_id"] for r in self.flags if r["verdict"] == "TP"}
        self.assertEqual(blind_ids & reached, set())
        self.assertEqual(len(CONFIRMED_FINDINGS), 17)
        self.assertEqual(sum(1 for c in CONFIRMED_FINDINGS if c.finding_id in reached), 14)

    def test_in_population_flags_only_name_pinned_tools(self):
        pinned = {(b, t) for b, ts in PINNED_POPULATION.items() for t in ts}
        for r in self.flags:
            if r["in_population"]:
                self.assertIn((r["benchmark"], r["tool"]), pinned)

    def test_heldout_update_user_info_reaches_all_four_confirmed_sites(self):
        # FINDINGS-VERIFIED.md's second instance of Finding 5, confirmed under contract by the
        # held-out audit at user_account.py:61-68: four truthiness guards, four true positives.
        hits = sorted(
            r["line"] for r in self.flags
            if r["tool"] == "update_user_info" and r["verdict"] == "TP"
        )
        self.assertEqual(hits, [61, 63, 65, 67])
        for r in self.flags:
            if r["tool"] == "update_user_info":
                self.assertTrue(r["in_population"])
                self.assertTrue(r["matched_finding_id"].startswith("Finding 5, instance 2"))

    def test_heldout_update_password_flag_is_a_false_positive(self):
        # update_password CONFORMS in the held-out audit (report/heldout_audit_summary.md); the
        # scanner's constant_success_return flag on it is a no-finding false positive, counted.
        rows = [r for r in self.flags if r["tool"] == "update_password"]
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["verdict"], "FP")
        self.assertIn("no confirmed finding", rows[0]["reason"])
        self.assertTrue(rows[0]["in_population"])


if __name__ == "__main__":
    unittest.main()
