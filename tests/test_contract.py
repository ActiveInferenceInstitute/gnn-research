import unittest
from copy import deepcopy

from contract import load_json, verify_reference, verify_registry
from dispatch import FUTURE_STUDIES, PLAN


class ContractTests(unittest.TestCase):
    def test_duplicate_assignment(self):
        plan = deepcopy(PLAN)
        plan[-1]["id"] = "09"
        with self.assertRaisesRegex(ValueError, "Duplicate id"):
            verify_registry(plan, FUTURE_STUDIES)

    def test_shared_scope_and_owner_are_canonical(self):
        for field, value in (
            ("branch", "codex/benchmark-v1"),
            ("brief", PLAN[0]["brief"].replace("ActiveInferenceInstitute", "other")),
        ):
            with self.subTest(field=field):
                plan = deepcopy(PLAN)
                plan[0][field] = value
                with self.assertRaises(ValueError):
                    verify_registry(plan, FUTURE_STUDIES)

    def test_future_study_assignment_cannot_enter_launch(self):
        plan = deepcopy(PLAN)
        plan[-1]["id"] = "11"
        with self.assertRaisesRegex(ValueError, "assignment set"):
            verify_registry(plan, FUTURE_STUDIES)
        with self.assertRaisesRegex(ValueError, "Future-study set"):
            verify_registry(PLAN, FUTURE_STUDIES[:-1])

    def test_registry_rejects_traversal(self):
        for field, value in (("repo", "../gnn-precedent"), ("branch", "codex/../10-precedent")):
            with self.subTest(field=field):
                plan = deepcopy(PLAN)
                plan[-1][field] = value
                with self.assertRaises(ValueError):
                    verify_registry(plan, FUTURE_STUDIES)

    def test_duplicate_json_keys_at_any_level(self):
        with self.assertRaisesRegex(ValueError, "Duplicate JSON key"):
            load_json(b'{"metrics":{"x":0,"x":1}}')

    def test_reference_envelope(self):
        envelope = {
            "schema": "gnn-research/reference-v1",
            "repository": "gnn-swarm-choice",
            "case": "01-swarm-choice",
            "stage": "synthetic",
            "source_sha256": "a" * 64,
            "metrics": {"repeat_net": 0, "fresh_net": 0, "stop_net": 0},
        }
        verify_reference(envelope, PLAN[2])
        for field, value in (
            ("source_sha256", "A" * 64),
            ("schema", "gnn-research/reference-v0"),
            ("case", "02-replication"),
            ("metrics", {"repeat_net": True, "fresh_net": 0, "stop_net": 0}),
            ("metrics", {"repeat_net": float("inf"), "fresh_net": 0, "stop_net": 0}),
            ("metrics", {"repeat_net": "0", "fresh_net": 0, "stop_net": 0}),
        ):
            with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                verify_reference(envelope | {field: value}, PLAN[2])
