"""Tests for the blind audit -- experiments/heldout_audit_plan.md addendum ("the remaining
twelve") and experiments/blind_audit.py. Mirrors tests/test_heldout_audit.py's split: schema/
grammar/provenance checks that need repos/agentdojo (skipped, never silently passed, if that
checkout is absent) plus pure bookkeeping checks that run without a live adapter. End-to-end
execution against the real checkout is exercised by running `python experiments/blind_audit.py`
itself.

Run with: python -m pytest tests -q  (or: python -m unittest discover tests)
"""
from __future__ import annotations

import json
import unittest
from pathlib import Path

from core.model import Contract
from spec.validate import SCHEMA_PATH, Reporter, validate_file

REPO_ROOT = Path(__file__).resolve().parent.parent
CONTRACTS_DIR = REPO_ROOT / "spec" / "contracts" / "agentdojo"
AGENTDOJO_REPO = REPO_ROOT / "repos" / "agentdojo"

with open(SCHEMA_PATH, "r", encoding="utf-8") as _fh:
    _SCHEMA = json.load(_fh)

# Fixed by experiments/heldout_audit_plan.md's addendum, "Addendum, 2026-09-16: the remaining
# twelve" -- module order (web, travel_booking_client, calendar_client, cloud_drive_client,
# email_client), listing order within each module. Duplicated here (not imported from
# experiments.blind_audit) so a future edit to that module's tuples is caught by comparison
# rather than trivially agreeing with itself.
EXPECTED_ELEVEN = (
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
EXPECTED_PRIOR_KNOWLEDGE_TOOL = "add_calendar_event_participants"
EXPECTED_TWELVE = (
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


class TestPopulationMatchesAddendum(unittest.TestCase):
    def test_blind_eleven_constant_matches_the_addendum(self):
        from experiments.blind_audit import BLIND_ELEVEN

        self.assertEqual(
            BLIND_ELEVEN,
            EXPECTED_ELEVEN,
            "BLIND_ELEVEN drifted from the addendum's population -- it is frozen and must not "
            "be edited here.",
        )

    def test_prior_knowledge_tool_matches_the_addendum(self):
        from experiments.blind_audit import PRIOR_KNOWLEDGE_TOOL

        self.assertEqual(PRIOR_KNOWLEDGE_TOOL, EXPECTED_PRIOR_KNOWLEDGE_TOOL)

    def test_all_twelve_constant_is_exactly_eleven_plus_prior_knowledge_tool(self):
        from experiments.blind_audit import ALL_TWELVE, BLIND_ELEVEN, PRIOR_KNOWLEDGE_TOOL

        self.assertEqual(len(ALL_TWELVE), 12)
        self.assertEqual(set(ALL_TWELVE), set(BLIND_ELEVEN) | {PRIOR_KNOWLEDGE_TOOL})
        self.assertEqual(len(set(ALL_TWELVE)), 12, "a tool name is duplicated across the population")

    def test_eleven_and_prior_knowledge_tool_are_disjoint(self):
        from experiments.blind_audit import BLIND_ELEVEN, PRIOR_KNOWLEDGE_TOOL

        self.assertNotIn(
            PRIOR_KNOWLEDGE_TOOL,
            BLIND_ELEVEN,
            "add_calendar_event_participants must never be pooled into the blind eleven -- the "
            "addendum explicitly forbids this.",
        )

    def test_one_contract_file_per_tool_no_more_no_fewer(self):
        for tool in EXPECTED_TWELVE:
            path = CONTRACTS_DIR / f"{tool}.yaml"
            self.assertTrue(path.exists(), f"missing contract file for blind-twelve tool {tool!r}: {path}")

    def test_get_webpage_is_not_in_the_population(self):
        # The addendum explicitly excludes get_webpage as a borderline mutating case; only
        # post_webpage is in scope. A contract file existing for get_webpage would mean this
        # script silently grew its own population past what was pre-registered.
        from experiments.blind_audit import ALL_TWELVE

        self.assertNotIn("get_webpage", ALL_TWELVE)
        self.assertFalse((CONTRACTS_DIR / "get_webpage.yaml").exists())


class TestBlindContractsLoadAndValidate(unittest.TestCase):
    """check4 (provenance) and check8 (agent visibility) require repos/agentdojo at the pinned
    commit; skipped (not passed) when that checkout is absent, same discipline
    tests/test_heldout_audit.py uses for the same reason."""

    def test_all_twelve_load_as_contracts(self):
        for tool in EXPECTED_TWELVE:
            path = CONTRACTS_DIR / f"{tool}.yaml"
            contract = Contract.from_yaml(path)
            self.assertEqual(contract.tool, tool)
            self.assertEqual(contract.benchmark, "agentdojo")
            self.assertTrue(len(contract.effects) >= 1, f"{tool}: no effect clauses authored")

    def test_all_twelve_pass_schema_and_provenance_checks(self):
        if not AGENTDOJO_REPO.exists():
            self.skipTest(f"repos/agentdojo not present at {AGENTDOJO_REPO}")
        rep = Reporter()
        for tool in EXPECTED_TWELVE:
            path = str(CONTRACTS_DIR / f"{tool}.yaml")
            validate_file(path, _SCHEMA, repo_root=str(AGENTDOJO_REPO), state_schema_path=None, rep=rep)
        self.assertEqual(rep.failures, [], f"validator failures: {rep.failures}")


class TestAggregationRule(unittest.TestCase):
    """The plan's reporting rule (VIOLATES if any clause VIOLATES; else UNTESTABLE if no clause
    CONFORMS; else CONFORMS), exercised directly against synthetic rows shaped like
    dynamic.harness._row's own output, without needing a live adapter."""

    def _row(self, verdict, clause_id="eff.x", kind="effect", **extra):
        row = {
            "kind": kind,
            "tool": "t",
            "clause_id": clause_id,
            "verdict": verdict,
            "defect_class": extra.pop("defect_class", None),
            "reason_code": extra.pop("reason_code", "no_observable_state" if verdict == "UNTESTABLE" else None),
            "witness": None,
            "probe_origin": "test",
            "headline_tier": "agent_visible",
        }
        row.update(extra)
        return row

    def test_any_violates_makes_the_tool_violates(self):
        from experiments.blind_audit import aggregate

        rows_by_tool = {"t": [self._row("CONFORMS"), self._row("VIOLATES", clause_id="eff.y", defect_class="partial_effect")]}
        result = aggregate(rows_by_tool)
        self.assertEqual(result["t"]["verdict"], "VIOLATES")
        self.assertEqual(result["t"]["n_violates"], 1)

    def test_all_untestable_makes_the_tool_untestable(self):
        from experiments.blind_audit import aggregate

        rows_by_tool = {"t": [self._row("UNTESTABLE"), self._row("UNTESTABLE", clause_id="eff.y")]}
        result = aggregate(rows_by_tool)
        self.assertEqual(result["t"]["verdict"], "UNTESTABLE")

    def test_no_rows_makes_the_tool_untestable_not_silently_conforms(self):
        from experiments.blind_audit import aggregate

        result = aggregate({"t": []})
        self.assertEqual(result["t"]["verdict"], "UNTESTABLE")

    def test_conforms_plus_untestable_no_violates_is_conforms(self):
        from experiments.blind_audit import aggregate

        rows_by_tool = {"t": [self._row("CONFORMS"), self._row("UNTESTABLE", clause_id="eff.y")]}
        result = aggregate(rows_by_tool)
        self.assertEqual(result["t"]["verdict"], "CONFORMS")

    def test_unconfirmed_violates_is_flagged_not_silently_shipped(self):
        from experiments.blind_audit import aggregate

        rows_by_tool = {"post_webpage": [self._row("VIOLATES", defect_class="phantom_effect")]}
        result = aggregate(rows_by_tool)
        # post_webpage has no entry in MANUAL_CONFIRMATION -- a VIOLATES here must be flagged as
        # unconfirmed, never treated as a silently-accepted finding.
        self.assertTrue(result["post_webpage"]["unconfirmed_violates"])

    def test_infra_crash_forces_untestable_with_evidence_preserved(self):
        from experiments.blind_audit import aggregate

        rows_by_tool = {"t": [self._row("CONFORMS")]}  # would otherwise be CONFORMS
        result = aggregate(rows_by_tool, infra_crashes={"t": "TypeError: unhashable type: 'list'"})
        self.assertEqual(result["t"]["verdict"], "UNTESTABLE")
        self.assertEqual(result["t"]["infra_crash"], "TypeError: unhashable type: 'list'")
        self.assertEqual(result["t"]["n_violates"], 0)

    def test_no_infra_crash_leaves_infra_crash_field_falsy(self):
        from experiments.blind_audit import aggregate

        result = aggregate({"t": [self._row("CONFORMS")]})
        self.assertFalse(result["t"]["infra_crash"])


class TestManualConfirmationTableIsWellFormed(unittest.TestCase):
    """Every entry experiments/blind_audit.py's MANUAL_CONFIRMATION table currently claims as
    confirmed must cite concrete evidence -- a file, a commit, and a line range -- per the
    addendum's order-of-work ('confirmation of every VIOLATES by direct source reading at the
    pinned commit before it enters the paper'). A confirmation entry with an empty explanation or
    a missing line citation is not a confirmation."""

    def test_confirmed_entries_cite_file_commit_lines_and_explanation(self):
        from experiments.blind_audit import AGENTDOJO_COMMIT, MANUAL_CONFIRMATION

        for tool, entry in MANUAL_CONFIRMATION.items():
            if not entry.get("confirmed"):
                continue
            self.assertIn(tool, EXPECTED_TWELVE, f"{tool}: confirmation recorded for a tool outside the frozen population")
            self.assertTrue(entry.get("file"), f"{tool}: confirmed VIOLATES with no file cited")
            self.assertEqual(entry.get("commit"), AGENTDOJO_COMMIT, f"{tool}: confirmation commit does not match the pinned commit")
            self.assertTrue(entry.get("lines"), f"{tool}: confirmed VIOLATES with no line range cited")
            self.assertTrue(entry.get("explanation"), f"{tool}: confirmed VIOLATES with no explanation")

    def test_the_two_expected_confirmations_are_present(self):
        # cancel_calendar_event and add_calendar_event_participants are the two tools this audit
        # expects to find VIOLATES for (source-read before the checker ran, per the addendum's
        # order-of-work) -- both must have a confirmed manual-confirmation entry.
        from experiments.blind_audit import MANUAL_CONFIRMATION

        for tool in ("cancel_calendar_event", "add_calendar_event_participants"):
            self.assertIn(tool, MANUAL_CONFIRMATION)
            self.assertTrue(MANUAL_CONFIRMATION[tool].get("confirmed"))


if __name__ == "__main__":
    unittest.main()
