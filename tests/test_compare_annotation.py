"""Tests for experiments/compare_annotation.py -- the second-reader comparison of
experiments/trace_soundness_plan.md sec 4.

The comparison's only non-trivial code path is extractor_fields(), which must profile each
annotated function exactly the way analysis/score_at_risk.py's ledger did. A regression here is
silent: main() catches any exception per function and reports it as "could not be profiled", so
a mis-wired call would turn every AgentDojo row into an error row instead of a comparison and
the disagreement list would quietly cover only the tau2 half of the population.
"""
from __future__ import annotations

import unittest
from pathlib import Path

from analysis.score_at_risk import AGENTDOJO_TASKS_FILE, TAU2_DOMAIN_TOOLKIT
from experiments.compare_annotation import extractor_fields

REPO_ROOT = Path(__file__).resolve().parent.parent


@unittest.skipUnless(
    TAU2_DOMAIN_TOOLKIT["telecom"][0].exists(), "pinned tau2 source archive not present"
)
class TestExtractorFieldsTau2(unittest.TestCase):
    def test_telecom_assertion_profiles_to_the_field_it_reads(self):
        fields, unresolved = extractor_fields("tau2/telecom/assert_data_refueling_amount")
        self.assertIn("data_refueling_gb", fields)
        self.assertFalse(unresolved)


@unittest.skipUnless(
    all(p.exists() for p in AGENTDOJO_TASKS_FILE.values()), "AgentDojo suites not present"
)
class TestExtractorFieldsAgentDojo(unittest.TestCase):
    def test_banking_utility_profiles_without_error(self):
        # Before the fix this raised AttributeError ('str' object has no attribute '_fields')
        # because agentdojo_task_profile was called with two strings instead of a ClassDef and
        # a helper index, and main() would have swallowed that into an error row.
        fields, unresolved = extractor_fields("agentdojo/banking/UserTask0.utility")
        self.assertIsInstance(fields, frozenset)
        self.assertTrue(fields, "a utility() that reads state must profile to a non-empty field set")
        self.assertIsInstance(unresolved, bool)

    def test_travel_utility_profiles_and_matches_the_ledger_profile(self):
        from analysis.score_at_risk import (
            _module_function_index,
            agentdojo_task_classes,
            agentdojo_task_profile,
        )

        cls = next(c for c in agentdojo_task_classes("travel") if c.name == "UserTask3")
        ledger = agentdojo_task_profile(cls, _module_function_index(str(AGENTDOJO_TASKS_FILE["travel"])))
        fields, unresolved = extractor_fields("agentdojo/travel/UserTask3.utility")
        self.assertEqual(fields, frozenset(ledger["attribute_names"]))
        self.assertEqual(unresolved, ledger["unresolved"])

    def test_unknown_class_raises_rather_than_returning_an_empty_set(self):
        with self.assertRaises(KeyError):
            extractor_fields("agentdojo/banking/NoSuchTask.utility")


class TestExtractorFieldsRejectsUnknownKind(unittest.TestCase):
    def test_unknown_kind_raises(self):
        with self.assertRaises(ValueError):
            extractor_fields("medagentbench/x/y")


if __name__ == "__main__":
    unittest.main()
