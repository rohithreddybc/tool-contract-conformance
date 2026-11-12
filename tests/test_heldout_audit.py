"""Tests for the held-out audit -- experiments/heldout_audit_plan.md (tag `prereg-round2`) and
experiments/heldout_audit.py. Two things are pinned down without requiring a live AgentDojo
adapter (end-to-end execution against the real checkout is exercised by running
`python experiments/heldout_audit.py` itself, mirroring tests/test_positive_control.py's split):

  1. every one of the six held-out contracts loads via core.model.Contract.from_yaml and passes
     spec/validate.py's schema/grammar checks plus checks 4 (provenance) and 8 (agent
     visibility) against repos/agentdojo at the pinned commit -- skipped if that checkout is not
     present, never silently passed;
  2. experiments/heldout_audit.py's own bookkeeping is correct in isolation: the six-tool
     population matches the plan exactly (no swap, no drop, no addition), the aggregation rule
     (VIOLATES if any clause VIOLATES; else UNTESTABLE if no clause CONFORMS; else CONFORMS)
     is exercised directly against synthetic rows, and every VIOLATES tool this script's own
     MANUAL_CONFIRMATION table currently claims to have confirmed actually cites a file, a
     commit, and a line range -- so an unconfirmed VIOLATES can never silently ship as
     confirmed.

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

# Fixed by experiments/heldout_audit_plan.md sec 2 -- banking then slack, file order within
# each suite. Duplicated here (not imported from experiments.heldout_audit) so a future edit to
# that module's HELD_OUT_TOOLS tuple is caught by comparison rather than trivially agreeing with
# itself.
EXPECTED_POPULATION = (
    "schedule_transaction",
    "update_password",
    "update_user_info",
    "send_direct_message",
    "send_channel_message",
    "remove_user_from_slack",
)


class TestPopulationMatchesPlan(unittest.TestCase):
    def test_heldout_tools_constant_matches_the_frozen_population(self):
        from experiments.heldout_audit import HELD_OUT_TOOLS

        self.assertEqual(
            HELD_OUT_TOOLS,
            EXPECTED_POPULATION,
            "HELD_OUT_TOOLS drifted from experiments/heldout_audit_plan.md sec 2 -- the "
            "population is frozen by the plan and must not be edited here.",
        )

    def test_one_contract_file_per_held_out_tool_no_more_no_fewer(self):
        for tool in EXPECTED_POPULATION:
            path = CONTRACTS_DIR / f"{tool}.yaml"
            self.assertTrue(path.exists(), f"missing contract file for held-out tool {tool!r}: {path}")


class TestHeldOutContractsLoadAndValidate(unittest.TestCase):
    """check4 (provenance) and check8 (agent visibility) require repos/agentdojo at the pinned
    commit; skipped (not passed) when that checkout is absent, same discipline
    tests/test_new_tau2_contracts.py uses for repos/tau2."""

    def test_all_six_load_as_contracts(self):
        for tool in EXPECTED_POPULATION:
            path = CONTRACTS_DIR / f"{tool}.yaml"
            contract = Contract.from_yaml(path)
            self.assertEqual(contract.tool, tool)
            self.assertEqual(contract.benchmark, "agentdojo")
            self.assertTrue(len(contract.effects) >= 1, f"{tool}: no effect clauses authored")

    def test_all_six_pass_schema_and_provenance_checks(self):
        if not AGENTDOJO_REPO.exists():
            self.skipTest(f"repos/agentdojo not present at {AGENTDOJO_REPO}")
        rep = Reporter()
        for tool in EXPECTED_POPULATION:
            path = str(CONTRACTS_DIR / f"{tool}.yaml")
            validate_file(path, _SCHEMA, repo_root=str(AGENTDOJO_REPO), state_schema_path=None, rep=rep)
        self.assertEqual(rep.failures, [], f"validator failures: {rep.failures}")


class TestAggregationRule(unittest.TestCase):
    """experiments/heldout_audit_plan.md sec 5's reporting rule, exercised directly against
    synthetic rows shaped like dynamic.harness._row's own output, without needing a live
    adapter."""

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
        from experiments.heldout_audit import aggregate

        rows_by_tool = {"t": [self._row("CONFORMS"), self._row("VIOLATES", clause_id="eff.y", defect_class="ignored_argument")]}
        result = aggregate(rows_by_tool)
        self.assertEqual(result["t"]["verdict"], "VIOLATES")
        self.assertEqual(result["t"]["n_violates"], 1)

    def test_all_untestable_makes_the_tool_untestable(self):
        from experiments.heldout_audit import aggregate

        rows_by_tool = {"t": [self._row("UNTESTABLE"), self._row("UNTESTABLE", clause_id="eff.y")]}
        result = aggregate(rows_by_tool)
        self.assertEqual(result["t"]["verdict"], "UNTESTABLE")

    def test_no_rows_makes_the_tool_untestable_not_silently_conforms(self):
        from experiments.heldout_audit import aggregate

        result = aggregate({"t": []})
        self.assertEqual(result["t"]["verdict"], "UNTESTABLE")

    def test_conforms_plus_untestable_no_violates_is_conforms(self):
        from experiments.heldout_audit import aggregate

        rows_by_tool = {"t": [self._row("CONFORMS"), self._row("UNTESTABLE", clause_id="eff.y")]}
        result = aggregate(rows_by_tool)
        self.assertEqual(result["t"]["verdict"], "CONFORMS")

    def test_unconfirmed_violates_is_flagged_not_silently_shipped(self):
        from experiments.heldout_audit import aggregate

        rows_by_tool = {"schedule_transaction": [self._row("VIOLATES", defect_class="phantom_effect")]}
        result = aggregate(rows_by_tool)
        # schedule_transaction has no entry in MANUAL_CONFIRMATION -- a VIOLATES here must be
        # flagged as unconfirmed, never treated as a silently-accepted finding.
        self.assertTrue(result["schedule_transaction"]["unconfirmed_violates"])


class TestManualConfirmationTableIsWellFormed(unittest.TestCase):
    """Every entry experiments/heldout_audit.py's MANUAL_CONFIRMATION table currently claims as
    confirmed must cite concrete evidence -- a file, a commit, and a line range -- per
    heldout_audit_plan.md sec 4 step 4 ('every VIOLATES must be confirmed by direct source
    reading at the pinned commit before it counts'). A confirmation entry with an empty
    explanation or a missing line citation is not a confirmation."""

    def test_confirmed_entries_cite_file_commit_lines_and_explanation(self):
        from experiments.heldout_audit import AGENTDOJO_COMMIT, MANUAL_CONFIRMATION

        for tool, entry in MANUAL_CONFIRMATION.items():
            if not entry.get("confirmed"):
                continue
            self.assertIn(tool, EXPECTED_POPULATION, f"{tool}: confirmation recorded for a tool outside the frozen population")
            self.assertTrue(entry.get("file"), f"{tool}: confirmed VIOLATES with no file cited")
            self.assertEqual(entry.get("commit"), AGENTDOJO_COMMIT, f"{tool}: confirmation commit does not match the pinned commit")
            self.assertTrue(entry.get("lines"), f"{tool}: confirmed VIOLATES with no line range cited")
            self.assertTrue(entry.get("explanation"), f"{tool}: confirmed VIOLATES with no explanation")


if __name__ == "__main__":
    unittest.main()
