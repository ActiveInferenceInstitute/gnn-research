"""Synthetic observation controls with known filtering and smoothing solutions."""

import hashlib
import json
import math
import tempfile
import unittest
from pathlib import Path

from scripts.stage_passive_control import REQUIRED, project, stage


def fixture() -> bytes:
    sections = dict(REQUIRED)
    sections["InitialParameterization"] = (
        "prior_yes=0.5\nemission_yes=0.75\nemission_no=0.25\nstay_yes=1\nenter_yes=0"
    )
    return "\n".join(f"## {key}\n{val}\n" for key, val in sections.items()).encode()


class PassiveControlTests(unittest.TestCase):
    def test_static_nonuniform_likelihood(self):
        model, result = project(fixture())
        self.assertIn(b"B={((1.0,), (0.0,)), ((0.0,), (1.0,))}", model)
        self.assertEqual(result["filtering"], [[0.75, 0.25], [0.5, 0.5]])
        self.assertEqual(result["smoothing"], [[0.5, 0.5], [0.5, 0.5]])
        self.assertAlmostEqual(result["negative_log_evidence_nats"], -math.log(3 / 16))
        self.assertAlmostEqual(sum(result["predictive_surprisal_nats"]), -math.log(3 / 16))

    def test_directional_transition(self):
        model, result = project(fixture().replace(b"stay_yes=1", b"stay_yes=0.5"))
        self.assertIn(b"B={((0.5,), (0.0,)), ((0.5,), (1.0,))}", model)
        self.assertAlmostEqual(result["filtering"][1][0], 1 / 6)
        self.assertAlmostEqual(result["smoothing"][0][0], 2 / 3)
        self.assertEqual(result["filtering"][1], result["smoothing"][1])

    def test_refuse_changes(self):
        for old, new in (
            (b"prior_yes=0.5", b"prior_yes=1.1"),
            (b"emission_yes=0.75", b"emission_yes=0.75\nemission_yes=0.75"),
            (b"emission_no=0.25", b"emission_no=2/8"),
            (b"stay_yes=1", b""),
            (b"1-prior_yes", b"prior_yes"),
            (b"u[1", b"u[2"),
            (b"DiscreteTime", b"ContinuousTime"),
            (b"## Time", b"## Time\n## Time"),
            (b"## Equations", b"## CustomDynamics\nx\n## Equations"),
        ):
            with self.subTest(old=old), self.assertRaises(ValueError):
                project(fixture().replace(old, new))
        with self.assertRaisesRegex(ValueError, "zero probability"):
            project(fixture().replace(b"0.75", b"1").replace(b"0.25", b"1"))

    def test_fresh_destination(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "input.md"
            source.write_bytes(fixture())
            destination = Path(tmp) / "stage"
            stage(source, destination)
            receipt = json.loads((destination / "oracle.json").read_bytes())
            self.assertEqual(receipt["source_sha256"], hashlib.sha256(fixture()).hexdigest())
            self.assertEqual(
                receipt["derived_sha256"],
                hashlib.sha256((destination / "model.md").read_bytes()).hexdigest(),
            )
            self.assertEqual(source.read_bytes(), fixture())
            with self.assertRaises(FileExistsError):
                stage(source, destination)
