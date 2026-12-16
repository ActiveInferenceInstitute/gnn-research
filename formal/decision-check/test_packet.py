"""Fail-closed checks against deliberately altered copies of the released evidence."""

import copy
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check


class ProofIntegrity(unittest.TestCase):
    def setUp(self):
        self.proof = check.read(check.ROOT / "receipt.json")["proof"]

    def test_source_manifest(self):
        digest = check.check_hashes()
        self.assertEqual(
            digest, check.read(check.ROOT / "receipt.json")["source_manifest_sha256"]
        )

    def test_declarations(self):
        check.validate_audit(self.proof)
        for section in ["upstream", "theorems", "packages"]:
            changed = copy.deepcopy(self.proof)
            changed[section].popitem()
            with self.subTest(section=section), self.assertRaises(ValueError):
                check.validate_audit(changed)

    def test_extra_axiom(self):
        for section in ["theorems", "upstream"]:
            changed = copy.deepcopy(self.proof)
            next(iter(changed[section].values())).append("unknownAssumption")
            with self.subTest(section=section), self.assertRaises(ValueError):
                check.validate_audit(changed)

    def test_placeholder(self):
        with tempfile.TemporaryDirectory() as td:
            file = Path(td) / "Candidate.lean"
            for invalid in ("sorry", "admit", "axiom", "sorryAx", "native_decide"):
                file.write_text(
                    "namespace Demo\ntheorem check : True := by "
                    + invalid
                    + "\nend Demo\n"
                )
                with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                    check.declarations(file)


if __name__ == "__main__":
    unittest.main()
