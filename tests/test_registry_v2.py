import unittest
from copy import deepcopy
from pathlib import Path

from gnn_research.registry import archive_identity, index, load, resolve


class RegistryTests(unittest.TestCase):
    def setUp(self):
        self.d = load(Path(__file__).resolve().parents[1] / "registry-v2.json")

    def test_aliases(self):
        self.assertEqual(len(self.d["repositories"]), 12)
        for r in self.d["repositories"]:
            self.assertIs(index(self.d)[r["historical"]], r)
            for k in r["studies"]:
                self.assertEqual(resolve(self.d, r["id"], k), Path(r["repository"]) / "studies" / k)
                self.assertEqual(
                    resolve(self.d, r["historical"], k), resolve(self.d, r["repository"], k)
                )
                self.assertRaises(ValueError, resolve, self.d, r["id"])
                self.assertRaises(
                    ValueError,
                    archive_identity,
                    r,
                    {"repository": r["repository"], "case": r["case"]},
                )
                self.assertEqual(
                    archive_identity(r, {"repository": r["historical"], "case": r["case"]}), r["id"]
                )

    def test_ambiguity_and_traversal(self):
        for k, v in [
            ("studies", ["../x"]),
            ("repository", "gnn-research"),
            ("historical", "gnn-domain-ants"),
            ("branch", "codex/99-x"),
            ("id", "H"),
        ]:
            data = deepcopy(self.d)
            data["repositories"][2][k] = v
            self.assertRaises(ValueError, index, data)
