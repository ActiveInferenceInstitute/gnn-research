"""Compatibility entry point for gnn_research.test_edition with upgraded presentation checks."""

import json
import math
import re
import sys
import unittest
from base64 import b64decode
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from urllib.parse import unquote

base = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(base / "packages"), str(base)]
from gnn_research import test_edition as _previous  # noqa: E402

from scripts.offline import Audit, digest  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT / "docs/manuscript"


@dataclass
class _EditionFigure:
    image: tuple[str, str] | None = None
    caption: list[str] | None = None


class _EditionAudit(Audit):
    _VOID_TAGS = {
        "area", "base", "br", "col", "embed", "hr", "img", "input", "link",
        "meta", "param", "source", "track", "wbr",
    }
    _CSS_RESOURCES = re.compile(
        r"@import\b|(?<![\w-])(?:url|(?:-webkit-)?image-set)\s*\(", re.IGNORECASE
    )
    _HIDDEN_CSS = re.compile(
        r"(?:^|[;{])\s*(?:display\s*:\s*none|visibility\s*:\s*hidden)"
        r"\s*(?:!\s*important\s*)?(?=[;}]|$)",
        re.IGNORECASE,
    )

    def __init__(self) -> None:
        super().__init__()
        self.illustrations: dict[str, _EditionFigure] = {}
        self.cover: tuple[str, str] | None = None
        self.author_blocks: list[list[str]] = []
        self._author_elements: list[str] = []
        self._figure: _EditionFigure | None = None
        self._caption: list[str] | None = None
        self._in_style = False
        self._in_cover = False

    def _check_css(self, css: str) -> None:
        if "/*" in css:
            css = re.sub(r"/\*.*?\*/", " ", css, flags=re.DOTALL)
        if self._CSS_RESOURCES.search(css):
            raise ValueError("Unexpected resource reference in offline CSS")
        if self._HIDDEN_CSS.search(css):
            raise ValueError("Unexpected hidden content in offline CSS")

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if len(attributes) != len(attrs):
            raise ValueError(f"Duplicate attributes on <{tag}>")
        if tag in {"base", "source"} or "srcset" in attributes:
            raise ValueError(f"Unexpected alternate source or base URL on <{tag}>")
        if tag in {"template", "noscript"} or "hidden" in attributes:
            raise ValueError(f"Unexpected hidden content on <{tag}>")
        if css := attributes.get("style"):
            self._check_css(css)
        super().handle_starttag(tag, attrs)

        if tag == "style":
            self._in_style = True
        author = tag == "div" and "author" in (attributes.get("class") or "").split()
        if author:
            if self._author_elements:
                raise ValueError("Nested author blocks")
            self.author_blocks.append([])
        if (author or self._author_elements) and tag not in self._VOID_TAGS:
            self._author_elements.append(tag)
        if tag == "br":
            self.handle_data(" ")

        if attributes.get("id") == "paper-cover":
            if (
                tag != "div"
                or "paper-cover" not in (attributes.get("class") or "").split()
                or self._figure is not None
                or self.illustrations
            ):
                raise ValueError("Unexpected paper cover container")
            self._in_cover = True
        elif self._in_cover and tag != "img":
            raise ValueError("Expected the cover image directly inside the paper cover")
        elif tag == "figure":
            label = attributes.get("id")
            if self._figure is not None or not label or not label.startswith("fig:"):
                raise ValueError(f"Unexpected figure binding: {label!r}")
            self._figure = self.illustrations[label] = _EditionFigure()
        elif tag == "img":
            if "src" not in attributes:
                raise ValueError("Expected exactly one image source")
            image = (attributes["src"], attributes["alt"])
            if self._figure is None:
                if not self._in_cover or self.cover is not None or "id" in attributes:
                    raise ValueError("Expected a single unlabelled image in the paper cover")
                self.cover = image
            else:
                if self._figure.image is not None:
                    raise ValueError("Multiple images bound to one figure")
                self._figure.image = image
        elif tag == "figcaption":
            if self._figure is None or self._figure.caption is not None:
                raise ValueError("Unbound or duplicate figure caption")
            self._caption = self._figure.caption = []

    def handle_endtag(self, tag):
        if self._in_cover and tag != "img":
            if tag != "div" or self.cover is None:
                raise ValueError("Unexpected end tag in the paper cover")
            self._in_cover = False
        if tag == "style":
            self._in_style = False
        if self._author_elements and self._author_elements[-1] == tag:
            self._author_elements.pop()
        if tag == "figure":
            if self._figure is None or self._caption is not None:
                raise ValueError("Unmatched figure end tag")
            self._figure = None
        elif tag == "figcaption":
            self._caption = None

    def handle_data(self, data):
        if self._in_style:
            self._check_css(data)
            return
        if self._author_elements:
            self.author_blocks[-1].append(data)
        if self._caption is not None:
            self._caption.append(data)

    def close(self):
        super().close()
        if self._in_style:
            raise ValueError("Unclosed style element")
        if self._author_elements:
            raise ValueError("Unclosed author block")
        if self._figure is not None:
            raise ValueError("Unclosed figure")
        if self._in_cover:
            raise ValueError("Unclosed paper cover")


def _normalize_text(text: str) -> str:
    return " ".join(text.split())


class ManuscriptTests(_previous.ManuscriptTests):
    def _assert_edition_image(
        self, image: tuple[str, str] | None, filename: str, expected_alt: str
    ) -> None:
        if image is None:
            self.fail(f"Missing embedded image: {filename}")
        source, alt = image
        prefix = "data:image/png;base64,"
        self.assertTrue(source.startswith(prefix), f"Expected an embedded PNG: {filename}")
        embedded = b64decode(source.removeprefix(prefix), validate=True)
        self.assertTrue(embedded.startswith(b"\x89PNG\r\n\x1a\n"), filename)
        self.assertTrue(
            embedded == (PAPER / "figures" / filename).read_bytes(),
            f"Embedded image does not match {filename}",
        )
        self.assertEqual(_normalize_text(alt), _normalize_text(expected_alt))

    def test_retained_offline_edition_matches_receipt_and_figures(self) -> None:
        edition = ROOT / "paper"
        receipt = json.loads((edition / "receipt.json").read_bytes())
        publication = json.loads((ROOT / "publication.json").read_bytes())
        rows = json.loads((PAPER / "figures/figure_registry.json").read_bytes())["figures"]

        pdf = edition / "gnn-research.pdf"
        html_bytes = (edition / "gnn-research.html").read_bytes()
        self.assertEqual(digest(pdf), receipt["pdf_sha256"])
        self.assertEqual(sha256(html_bytes).hexdigest(), receipt["offline_sha256"])
        body = html_bytes.decode("utf-8")
        doi = receipt["manuscript_doi"]
        self.assertEqual(doi, receipt["doi_status"])
        self.assertEqual(doi, publication["doi"])

        audit = _EditionAudit()
        audit.feed(body)
        audit.close()
        self.assertEqual(len(audit.author_blocks), 1)
        author = _normalize_text("".join(audit.author_blocks[0]))
        self.assertRegex(author, r"\bDaniel Ari Friedman\b")
        self.assertRegex(author, rf"\bDOI\s+{re.escape(doi)}(?=\s|$)")
        self.assertEqual(re.findall(r"\b10\.\d{4,}/\S+", author), [doi])
        missing = {
            target
            for target in audit.links
            if target and target not in audit.labels and unquote(target) not in audit.labels
        }
        self.assertEqual(missing, set())
        self.assertEqual(len(audit.links), receipt["internal_links"])
        self.assertEqual(audit.maths, receipt["mathml"])
        self.assertEqual(audit.figures, receipt["figures"])

        by_label = {row["label"]: row for row in rows}
        self.assertEqual(audit.illustrations.keys(), by_label.keys())
        self.assertEqual({label for label in audit.labels if label.startswith("fig:")}, by_label.keys())
        self._assert_edition_image(audit.cover, "cover.png", publication["alt"])
        # Figure numbers follow the HTML's source order, not registry order.
        smart_quotes = str.maketrans("‘’“”", "''\"\"")
        for number, (label, figure) in enumerate(audit.illustrations.items(), 1):
            with self.subTest(label=label):
                row = by_label[label]
                self._assert_edition_image(figure.image, row["filename"], row["metadata"]["alt_text"])
                if figure.caption is None:
                    self.fail("Missing figure caption")
                self.assertEqual(
                    _normalize_text("".join(figure.caption).translate(smart_quotes)),
                    _normalize_text(f"Figure {number}: {row['caption']}".translate(smart_quotes)),
                )

    def test_publication_inputs(self) -> None:
        pilot = json.loads((ROOT / "evidence/pilot.json").read_text())
        rows = json.loads((PAPER / "figures/figure_registry.json").read_text())["figures"]
        from gnn_research.publication import comparison

        held = comparison(json.loads((ROOT / "evidence/generative.json").read_bytes()))
        primary_files = {f"fig:panel{i}": f"panel-{i}.png" for i in range(1, 8)}
        study_files = {
            "fig:design": "design.png",
            "fig:ties": "ties.png",
            "fig:margins": "margins.png",
        }
        expected_files = primary_files | study_files
        paired_present = (ROOT / "domain.json").exists()
        if paired_present:
            expected_files["fig:paired"] = "paired.png"
        by_label = {row["label"]: row for row in rows}
        self.assertEqual(len(rows), len(expected_files))
        self.assertEqual(
            {label: row["filename"] for label, row in by_label.items()}, expected_files
        )
        if paired_present:
            paired = by_label["fig:paired"]
            text = (PAPER / "04_discussion.md").read_text()
            for field in (paired["label"], paired["caption"], paired["metadata"]["alt_text"]):
                self.assertIn(field, text)
        self.assertEqual(len(pilot["panels"]), 4)
        extra = json.loads((ROOT / "evidence/robustness.json").read_text())
        panels = pilot["panels"] + [
            extra["panel"],
            json.loads((ROOT / "evidence/extension.json").read_text())["plot"],
            held,
        ]
        for i, (label, panel) in enumerate(zip(primary_files, panels, strict=True), 1):
            row = by_label[label]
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
        body = "\n".join(path.read_text() for path in sorted(PAPER.glob("0[0-5]_*.md")))
        chapters = {
            "fig:design": "02_methods.md",
            "fig:ties": "03_results.md",
            "fig:margins": "04_discussion.md",
        }
        for label, chapter_name in chapters.items():
            row = by_label[label]
            self.assertGreater((PAPER / "figures" / row["filename"]).stat().st_size, 3000)
            chapter = (PAPER / chapter_name).read_text()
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
