"""Build a disposable consumer from the canonical reviewed inputs."""
import tempfile
import shutil
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch
from scripts import export_public as m


class Exports(TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        (self.root / "domain.json").write_text("{}")
        for name, dest in [("methods", "methods"), ("public-runner", "round")]:
            shutil.copy2(m.HUB / (name + ".lock.json"), self.root / (dest + ".lock.json"))
        self.entries = m.inventory(self.root)

    def test_sync(self):
        with self.assertRaisesRegex(ValueError, "export drift"):
            m.export(self.root)
        m.export(self.root, apply=True)
        self.assertEqual(len(self.entries), m.export(self.root))
        p = self.root / "public_core/gnn_round/native.py"
        p.write_text("uncommitted")
        with self.assertRaisesRegex(ValueError, "local edits"):
            m.export(self.root, apply=True)
        self.assertEqual(p.read_text(), "uncommitted")

    def test_frozen(self):
        p = self.root / "studies/second"
        p.mkdir(parents=True)
        (p / "protocol.json").write_text("{}")
        with self.assertRaisesRegex(ValueError, "frozen protocol"):
            m.export(self.root, apply=True)

    def test_rollback(self):
        original = m.os.replace
        def attempt(src, dest):
            if dest.name == "native.py":
                raise OSError("interrupted")
            return original(src, dest)
        with patch.object(m.os, "replace", side_effect=attempt):
            with self.assertRaisesRegex(OSError, "interrupted"):
                m.export(self.root, apply=True)
        self.assertFalse(any(p for p in self.root.rglob("*") if p.is_file() and p.suffix == ".py"))

    def test_link_refused(self):
        (self.root / "public_core").symlink_to(self.root)
        with self.assertRaisesRegex(ValueError, "unsafe destination"):
            m.export(self.root, apply=True)
