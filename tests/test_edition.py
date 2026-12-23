"""Compatibility entry point for gnn_research.test_edition with upgraded presentation checks."""

from pathlib import Path
import json
import math
import re
import sys
import unittest

base = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(base / "packages"), str(base)]
from gnn_research import test_edition as _previous  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT / "docs/manuscript"


class ManuscriptTests(_previous.ManuscriptTests):
    def test_publication_inputs(self) -> None:
        pilot = json.loads((ROOT / "evidence/pilot.json").read_text())
        rows = json.loads((PAPER / "figures/figure_registry.json").read_text())["figures"]
        from gnn_research.publication import comparison

        held = comparison(json.loads((ROOT / "evidence/generative.json").read_bytes()))
        if (ROOT / "domain.json").exists():
            paired = rows.pop()
            self.assertEqual(paired["filename"], "paired.png")
            text = (PAPER / "04_discussion.md").read_text()
            for field in (paired["label"], paired["caption"], paired["metadata"]["alt_text"]):
                self.assertIn(field, text)
        self.assertEqual(len(rows), 10)
        self.assertEqual(len(pilot["panels"]), 4)
        extra = json.loads((ROOT / "evidence/robustness.json").read_text())
        primary = rows[:7]
        for i, (panel, row) in enumerate(
            zip(
                pilot["panels"]
                + [extra["panel"], json.loads((ROOT / "evidence/extension.json").read_text())["plot"], held],
                primary,
                strict=True,
            ),
            1,
        ):
            self.assertEqual(len(panel["labels"]), len(panel["values"]))
            self.assertTrue(panel["values"])
            self.assertTrue(
                all(type(n) in (int, float) and math.isfinite(n) for n in panel["values"])
            )
            self.assertEqual(panel["caption"].strip().replace("\n", " "), row["caption"])
            self.assertGreater((PAPER / "figures" / row["filename"]).stat().st_size, 3000)
            chapter = (
                PAPER / ("00" + chr(96 + i) + "_plate.md" if i < 5 else "03_results.md")
            ).read_text()
            self.assertIn(row["label"], chapter)
            self.assertIn(row["caption"], chapter)
            self.assertIn(row["metadata"]["alt_text"], chapter)
        new = rows[7:]
        self.assertEqual(
            [(row["filename"], row["label"]) for row in new],
            [("design.png", "fig:design"), ("ties.png", "fig:ties"), ("margins.png", "fig:margins")],
        )
        body = "\n".join(path.read_text() for path in sorted(PAPER.glob("0[0-5]_*.md")))
        chapters = {
            "design.png": "02_methods.md",
            "ties.png": "03_results.md",
            "margins.png": "04_discussion.md",
        }
        for row in new:
            self.assertGreater((PAPER / "figures" / row["filename"]).stat().st_size, 3000)
            chapter = (PAPER / chapters[row["filename"]]).read_text()
            self.assertIn(row["caption"], chapter)
            self.assertIn(row["metadata"]["alt_text"], chapter)
            self.assertIn(f"figures/{row['filename']}", chapter)
            self.assertIn(f"[@{row['label']}]", body)
        self.assertTrue((PAPER / "figures/cover.png").is_file())
        self.assertGreater((PAPER / "figures/cover.png").stat().st_size, 50000)

    def test_formal_blocks_equations_and_figures_are_referenced(self) -> None:
        files = sorted(PAPER.glob("0[0-5]_*.md"))
        body = "\n".join(path.read_text() for path in files)
        formal = re.findall(
            r":::\s*\{[^}]*#((?:def|prop|lem|ex|claim|ax|cor|thm|rem):[\w-]+)[^}]*\}",
            body,
        )
        self.assertGreaterEqual(len(formal), 9)
        self.assertIn("def:gate-errors", formal)
        self.assertIn("def:failure-scope", formal)
        self.assertIn("prop:deletion-bound", formal)
        self.assertNotRegex(body, r"\b(?:Definition|Proposition|Theorem|Lemma|Example) \d+")
        for label in formal:
            self.assertIn(f"[@{label}]", body)
        equations = re.findall(r"\{#eq:([\w-]+)\}", body)
        self.assertGreaterEqual(len(equations), 13)
        for key in equations:
            self.assertIn(f"[@eq:{key}]", body)
        tables = re.findall(r"\{#tbl:([\w-]+)\}", body)
        self.assertGreaterEqual(len(tables), 7)
        for key in tables:
            self.assertIn(f"[@tbl:{key}]", body)
        registry = json.loads((PAPER / "figures/figure_registry.json").read_text())["figures"]
        for row in registry:
            self.assertIn(f"[@{row['label']}]", body, row["label"])


if __name__ == "__main__":
    unittest.main()
