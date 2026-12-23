"""Compatibility entry point for gnn_research.test_integration with upgraded figure count."""

from pathlib import Path
import sys

base = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(base / "packages"), str(base)]
from gnn_research import test_integration as _previous  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


class PublicationIntegration(_previous.PublicationIntegration):
    def test_all_registered_images(self):
        from struct import unpack

        for f in (ROOT / "docs/manuscript/figures").glob("*.png"):
            png = f.read_bytes()
            self.assertEqual(png[:8], b"\x89PNG\r\n\x1a\n")
            w, h = unpack(">II", png[16:24])
            self.assertGreaterEqual(w, 1800)
            self.assertGreaterEqual(h, 650)
        self.assertEqual(
            len(list((ROOT / "docs/manuscript/figures").glob("*.png"))),
            11 + int((ROOT / "domain.json").exists()),
        )


if __name__ == "__main__":
    import runpy

    runpy.run_module("gnn_research.test_integration", run_name="__main__")
