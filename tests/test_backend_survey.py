"""Synthetic fixtures for the non-scoring survey audit."""

import unittest

from scripts.audit_backend_survey import audit


def sample():
    identity = {"source": "a.md", "model_id": "a", "source_sha256": "a" * 64}
    energy = {
        "family": "categorical",
        "units": "nats",
        "vfe": [1.0],
        "complexity": [0.3],
        "expected_negative_log_likelihood": [0.7],
        "predictive_surprisal": [0.8],
        "posterior_kl_gap": [0.2],
        "posterior_entropy": [0.5],
        "efe_by_action": [[1, 0.6]],
        "risk": [[0.5, 0.4]],
        "ambiguity": [[0.5, 0.2]],
        "information_gain": [[0.1, 0.2]],
    }
    return {
        "schema": "gnn.backend_survey/v1",
        "run_id": "test",
        "frameworks": ["first", "second"],
        "model_count": 1,
        "counts": {"posterior": 1, "unsupported": 1},
        "rows": [
            dict(
                identity,
                framework="first",
                status="posterior",
                artifact_sha256="1" * 64,
                seconds=2.5,
                energy=energy,
                views={"state": {"steps": 1, "family": "categorical"}},
            ),
            dict(identity, framework="second", status="unsupported"),
        ],
    }


class SurveyTests(unittest.TestCase):
    def test_audit(self):
        result = audit(sample())
        self.assertEqual(result["posterior_median_seconds"], {"first": 2.5, "second": None})
        self.assertEqual(len(result["filter_checks"]), 1)

    def test_receipt_faults(self):
        for fault in ("missing", "repeat", "source", "unsupported", "count", "invalid"):
            data = sample()
            rows = data["rows"]
            if fault == "missing":
                rows.pop()
            if fault == "repeat":
                rows.append(rows[0])
            if fault == "source":
                rows[1]["source_sha256"] = "c" * 64
            if fault == "unsupported":
                rows[1]["energy"] = {}
            if fault == "count":
                data["counts"] = {}
            if fault == "invalid":
                rows[0]["seconds"] = float("nan")
            with self.subTest(fault=fault), self.assertRaises(ValueError):
                audit(data)

    def test_bad_decompositions(self):
        for name, value in (
            ("complexity", [1]),
            ("vfe", [False]),
            ("ambiguity", [[1, 2]]),
            ("risk", [[0.5]]),
            ("posterior_kl_gap", [-1]),
            ("vfe", []),
        ):
            data = sample()
            data["rows"][0]["energy"][name] = value
            with self.subTest(name=name), self.assertRaises(ValueError):
                audit(data)
