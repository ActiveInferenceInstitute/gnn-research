"""Build a disposable consumer from the canonical reviewed inputs."""
import json
import shutil
import subprocess
import sys
import tempfile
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

    def test_sibling_consumer_from_both_entry_points(self):
        consumer = Path("..") / self.root.name
        with tempfile.TemporaryDirectory(dir=self.root.parent) as sibling:
            for script, flags in (
                ("export_public.py", ["--apply"]),
                ("export_public.py", []),
                ("export_methods.py", []),
            ):
                with self.subTest(script=script, flags=flags):
                    if script == "export_methods.py":
                        (self.root / "run.sh").unlink()
                    result = subprocess.run(
                        [sys.executable, m.HUB / "scripts" / script, consumer, *flags],
                        cwd=sibling,
                        capture_output=True,
                        text=True,
                    )
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(
                        result.stdout.strip(), f"{len(self.entries)} locked files checked"
                    )
                    self.assertEqual(m.export(self.root), len(self.entries))

    def test_consumer_symlink_refused(self):
        link = self.root / "alias"
        link.symlink_to(self.root, target_is_directory=True)
        with self.assertRaisesRegex(ValueError, "supply a domain checkout"):
            m.export(link, apply=True)
        self.assertFalse((self.root / "run.sh").exists())

    def test_unrecorded_local_edits(self):
        runner = "public_core/gnn_round/native.py"
        lock = self.root / "round.lock.json"
        old = json.loads(lock.read_text())
        del old["files"][runner]
        old_bytes = json.dumps(old)
        lock.write_text(old_bytes)

        for rel in ("run.sh", runner):
            p = self.root / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text("uncommitted")
            for apply in (False, True):
                with self.subTest(path=rel, apply=apply):
                    with self.assertRaisesRegex(ValueError, "local edits " + rel):
                        m.export(self.root, apply=apply)
                    self.assertEqual(p.read_text(), "uncommitted")
                    self.assertEqual(lock.read_text(), old_bytes)
            p.unlink(missing_ok=True)

    def test_migration_accepts_matching_destinations(self):
        methods_lock = self.root / "methods.lock.json"
        methods = json.loads(methods_lock.read_text())
        name = next(iter(methods["files"]))
        method = Path("vendor/gnn_research") / name
        installed = self.root / method
        installed.parent.mkdir(parents=True)
        installed.write_bytes(b"previous release\n")
        methods["files"][name] = m.sha(installed)
        methods_lock.write_text(json.dumps(methods))

        runner = Path("public_core/gnn_round/native.py")
        round_lock = self.root / "round.lock.json"
        old_round = json.loads(round_lock.read_text())
        del old_round["files"][runner.as_posix()]
        round_lock.write_text(json.dumps(old_round))
        for rel in (Path("run.sh"), runner):
            dest = self.root / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(self.entries[rel][0], dest)

        self.assertEqual(m.export(self.root, apply=True), len(self.entries))
        for rel in (method, Path("methods.lock.json"), Path("round.lock.json")):
            self.assertEqual((self.root / rel).read_bytes(), self.entries[rel][0].read_bytes())

    def test_rxinfer_6_4_opt_in(self):
        m.export(self.root, apply=True)
        with self.assertRaisesRegex(ValueError, "export drift"):
            m.export(self.root, rxinfer_6_4=True)

        result = subprocess.run(
            [sys.executable, str(m.HUB / "scripts/export_public.py"), str(self.root),
             "--rxinfer-6-4", "--apply"],
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        draft = m.HUB / "protocols/2026-12-26-rxinfer-6.4"
        rx = Path("vendor/gnn_research/rx")
        for rel, (src, _, _) in self.entries.items():
            with self.subTest(path=rel):
                if rel == Path("methods.lock.json"):
                    src = draft / rel
                elif rel.is_relative_to(rx):
                    src = draft / "rx" / rel.relative_to(rx)
                self.assertEqual((self.root / rel).read_bytes(), src.read_bytes())

    def test_frozen_rxinfer_6_4_migration(self):
        study = self.root / "studies/second"
        study.mkdir(parents=True)
        for draft_installed in (False, True):
            m.export(self.root, apply=True, rxinfer_6_4=draft_installed)
            for name in ("protocol.json", "freeze.json"):
                with self.subTest(draft_installed=draft_installed, marker=name):
                    marker = study / name
                    marker.write_text("{}")
                    try:
                        with self.assertRaisesRegex(ValueError, "frozen protocol"):
                            m.export(self.root, apply=True, rxinfer_6_4=not draft_installed)
                        self.assertEqual(
                            m.export(self.root, rxinfer_6_4=draft_installed), len(self.entries),
                        )
                    finally:
                        marker.unlink()

    def test_frozen(self):
        p = self.root / "studies/second"
        p.mkdir(parents=True)
        (p / "protocol.json").write_text("{}")
        with self.assertRaisesRegex(ValueError, "frozen protocol"):
            m.export(self.root, apply=True)

    def test_uninspectable_study_registrations(self):
        m.export(self.root, apply=True)
        methods_lock = self.root / "methods.lock.json"
        before = methods_lock.read_bytes()
        studies = self.root / "studies"
        studies.write_text("not a directory")
        for obstruction in ("regular file", "study symlink loop"):
            with self.subTest(obstruction=obstruction):
                if obstruction == "study symlink loop":
                    studies.unlink()
                    studies.mkdir()
                    (studies / "loop").symlink_to("loop")
                self.assertEqual(m.export(self.root), len(self.entries))
                with self.assertRaisesRegex(ValueError, "cannot inspect study registrations"):
                    m.export(self.root, apply=True, rxinfer_6_4=True)
                self.assertEqual(methods_lock.read_bytes(), before)

    def test_linked_study_marker_is_frozen(self):
        study = self.root / "registration"
        study.mkdir()
        (study / "freeze.json").symlink_to("missing-freeze.json")
        studies = self.root / "studies"
        studies.mkdir()
        (studies / "linked").symlink_to(study, target_is_directory=True)
        with self.assertRaisesRegex(ValueError, "frozen protocol"):
            m.export(self.root, apply=True, rxinfer_6_4=True)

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
