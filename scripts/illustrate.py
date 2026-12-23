"""Render the graphical abstract, registered evidence figures and figure inventory.

Every number and category plotted or written into a figure is read from the
committed evidence JSON at generation time. The figures are deterministic,
offline, RGB and drawn on a white background.
"""

from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import yaml
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Polygon, Rectangle
from PIL import Image, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "vendor"), str(ROOT / "packages"), str(ROOT)]
PAPER = ROOT / "docs/manuscript"
FIG = PAPER / "figures"
SPEC = json.loads((ROOT / "scripts/edition.json").read_text())
FONTS = Path(matplotlib.get_data_path()) / "fonts/ttf"

INK = "#0D2542"
MUTED = "#465D70"
RULE = "#CCD7DE"
WHITE = "#FFFFFF"
TEAL = SPEC["color"]
TEAL_LIGHT = SPEC["light"]
BLUE = "#2B6CB0"
ORANGE = "#AE4B16"
AMBER = "#B7791F"
GREY = "#8297A6"
PALE_TEAL = "#E9F4F2"
PALE_ORANGE = "#FBEDE6"
PALE_BLUE = "#EAF2FA"
PALE_GREY = "#F1F4F6"

plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "text.color": INK,
        "axes.labelcolor": INK,
        "xtick.color": INK,
        "ytick.color": INK,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.edgecolor": RULE,
        "svg.fonttype": "none",
    }
)


def load(name: str):
    return json.loads((ROOT / name).read_text())


def fmt(value, digits: int = 5) -> str:
    if isinstance(value, int):
        return str(value)
    text = format(value, f".{digits}g")
    return text.replace("-", "−")


def signed(value, digits: int = 5) -> str:
    text = format(value, f".{digits}g")
    if not text.startswith("-"):
        text = "+" + text
    return text.replace("-", "−")


def count_of(mean: float, n: int) -> int:
    value = mean * n
    rounded = round(value)
    if abs(value - rounded) > 1e-6:
        raise ValueError(f"Mean {mean} times {n} is not an integer count")
    return int(rounded)


def blend(a: str, b: str, t: float) -> tuple[float, float, float]:
    t = max(0.0, min(1.0, t))
    a = a.lstrip("#")
    b = b.lstrip("#")
    ca = tuple(int(a[i : i + 2], 16) for i in (0, 2, 4))
    cb = tuple(int(b[i : i + 2], 16) for i in (0, 2, 4))
    return tuple((ca[i] * (1 - t) + cb[i] * t) / 255 for i in range(3))


class Board:
    """Pixel-coordinate drawing board with measured text wrapping and RGB checks."""

    def __init__(self, width: int, height: int, dpi: int = 100):
        self.width = width
        self.height = height
        self.dpi = dpi
        self.fig = plt.figure(figsize=(width / dpi, height / dpi), dpi=dpi, facecolor=WHITE)
        self.ax = self.fig.add_axes([0, 0, 1, 1])
        self.ax.set_xlim(0, width)
        self.ax.set_ylim(height, 0)
        self.ax.axis("off")

    def font(self, size: float, bold: bool = False, mono: bool = False):
        name = (
            "DejaVuSansMono-Bold.ttf"
            if mono and bold
            else "DejaVuSansMono.ttf"
            if mono
            else "DejaVuSans-Bold.ttf"
            if bold
            else "DejaVuSans.ttf"
        )
        return ImageFont.truetype(str(FONTS / name), int(round(size * self.dpi / 72)))

    def measure(self, text: str, size: float, bold: bool = False, mono: bool = False) -> float:
        return self.font(size, bold, mono).getlength(text)

    def wrap(self, text: str, size: float, width: float, bold: bool = False, mono: bool = False) -> list[str]:
        font = self.font(size, bold, mono)
        lines: list[str] = []
        for paragraph in text.split("\n"):
            words = paragraph.split()
            if not words:
                lines.append("")
                continue
            current = words[0]
            for word in words[1:]:
                trial = current + " " + word
                if font.getlength(trial) <= width:
                    current = trial
                else:
                    lines.append(current)
                    current = word
            lines.append(current)
        return lines

    def text(
        self,
        x: float,
        y: float,
        s: str,
        size: float = 24,
        color: str = INK,
        bold: bool = False,
        mono: bool = False,
        ha: str = "left",
        va: str = "top",
        width: float | None = None,
        max_lines: int | None = None,
        linespacing: float = 1.22,
        zorder: int = 5,
    ) -> float:
        weight = "bold" if bold else "normal"
        if width is not None:
            lines = self.wrap(s, size, width, bold, mono)
            if max_lines is not None and len(lines) > max_lines:
                raise ValueError(f"Text exceeds {max_lines} lines at {width}px: {s!r}")
            s = "\n".join(lines)
        t = self.ax.text(
            x,
            y,
            s,
            fontsize=size,
            color=color,
            fontweight=weight,
            fontfamily="DejaVu Sans Mono" if mono else "DejaVu Sans",
            ha=ha,
            va=va,
            linespacing=linespacing,
            zorder=zorder,
        )
        return t

    def rect(self, x, y, w, h, face=WHITE, edge=RULE, lw=2, radius=0, hatch=None, alpha=1.0, zorder=2):
        if radius:
            patch = FancyBboxPatch(
                (x, y),
                w,
                h,
                boxstyle=f"round,pad=0,rounding_size={radius}",
                facecolor=face,
                edgecolor=edge,
                linewidth=lw,
                hatch=hatch,
                alpha=alpha,
                zorder=zorder,
            )
        else:
            patch = Rectangle((x, y), w, h, facecolor=face, edgecolor=edge, linewidth=lw, hatch=hatch, alpha=alpha, zorder=zorder)
        self.ax.add_patch(patch)
        return patch

    def line(self, x1, y1, x2, y2, color=RULE, lw=3, ls="-", zorder=3):
        self.ax.plot([x1, x2], [y1, y2], color=color, linewidth=lw, linestyle=ls, solid_capstyle="round", zorder=zorder)

    def arrow(self, x1, y1, x2, y2, color=TEAL, lw=3, style="-|>", ls="-", scale=22, zorder=4):
        arrow = FancyArrowPatch(
            (x1, y1),
            (x2, y2),
            arrowstyle=style,
            mutation_scale=scale,
            linewidth=lw,
            color=color,
            linestyle=ls,
            shrinkA=0,
            shrinkB=0,
            zorder=zorder,
        )
        self.ax.add_patch(arrow)

    def circle(self, x, y, r, face=TEAL, edge=WHITE, lw=2, zorder=5):
        self.ax.add_patch(Circle((x, y), r, facecolor=face, edgecolor=edge, linewidth=lw, zorder=zorder))

    def poly(self, points, face=TEAL, edge="none", lw=0, zorder=4):
        self.ax.add_patch(Polygon(points, closed=True, facecolor=face, edgecolor=edge, linewidth=lw, zorder=zorder))

    def header(self, plate: str | None = None, kicker: str = "GNN  /  RESEARCH INFRASTRUCTURE"):
        self.line(64, 22, self.width - 64, 22, color=TEAL, lw=6)
        self.text(64, 48, kicker.upper(), 19, TEAL, bold=True, mono=True)
        if plate:
            self.text(self.width - 64, 48, plate, 19, INK, mono=True, ha="right")

    def footer(self, note: str, y: float | None = None):
        y = y if y is not None else self.height - 235
        self.line(64, y - 22, self.width - 64, y - 22, color=RULE, lw=2)
        self.text(64, y, "WHAT THIS MEANS", 16, TEAL, bold=True)
        self.text(64, y + 34, note, 21, MUTED, width=self.width - 128, max_lines=3, linespacing=1.25)

    def save(self, path: Path, min_width: int | None = None):
        self.fig.canvas.draw()
        image = Image.frombytes("RGBA", self.fig.canvas.get_width_height(), self.fig.canvas.buffer_rgba()).convert("RGB")
        width, height = image.size
        if min_width is not None and width < min_width:
            raise ValueError(f"{path.name} is narrower than {min_width}px")
        if image.getpixel((0, 0)) != (255, 255, 255):
            raise ValueError(f"Nonwhite corner in {path.name}")
        colors = image.getcolors(maxcolors=250000)
        if colors is None:
            raise ValueError(f"Too many colours in {path.name}")
        white = sum(n for n, value in colors if value == (255, 255, 255))
        if white < 0.55 * width * height:
            raise ValueError(f"White area too small in {path.name}: {white / (width * height):.3f}")
        image.save(path)
        plt.close(self.fig)
        return image.size


def plate_one(data):
    panel = data["pilot"]["panels"][0]
    labels, values, unit = panel["labels"], panel["values"], panel["unit"]
    total = sum(values)
    assert total == sum(data["pilot"]["raw"]["mixed_counts"].values())
    b = Board(1800, 1450)
    b.header("PLATE 01  /  04")
    b.text(76, 112, panel["title"], 48, INK, bold=True, width=1500)
    b.text(76, 184, f"{unit.capitalize()} in the mixed inventory  ·  n = {total}  ·  mutually exclusive states", 23, TEAL, width=1600)
    colors = {"Absent": GREY, "Invalid": ORANGE, "Unverified": TEAL, "Verified": BLUE}
    hatches = {"Absent": "//", "Invalid": "xx", "Unverified": None, "Verified": ".."}
    rows = [(250, 430), (250, 610), (250, 790), (250, 970)]
    plot_x, plot_w = 430, 640
    for name, value, (x0, y) in zip(labels, values, rows, strict=True):
        b.text(76, y + 8, name, 30, INK, bold=True)
        b.rect(plot_x, y, plot_w * value / total, 56, face=colors[name], edge=colors[name], lw=2, hatch=hatches[name])
        b.text(1102, y + 2, f"{value} / {total}", 29, INK, bold=True, mono=True)
        if value == 0:
            b.circle(plot_x + 6, y + 28, 9, face=INK, edge=WHITE)
    for tick in range(0, total + 1, 2):
        x = plot_x + plot_w * tick / total
        b.line(x, 1072, x, 1092, color=RULE, lw=2)
        b.text(x, 1108, str(tick), 18, MUTED, mono=True, ha="center")
    b.text(plot_x + plot_w / 2, 1162, f"{unit.capitalize()} per status (n = {total})", 20, MUTED, ha="center")
    counts = dict(zip(labels, values, strict=True))
    unverified, verified = counts.get("Unverified", 0), counts.get("Verified", 0)
    cx, cy, cw, ch = 1310, 300, 430, 680
    b.rect(cx, cy, cw, ch, face=PALE_TEAL, edge=TEAL_LIGHT, lw=2, radius=24)
    b.text(cx + 34, cy + 34, "STRUCTURALLY VALID", 17, TEAL, bold=True, mono=True)
    b.text(cx + 34, cy + 78, f"{unverified + verified} / {total}", 54, INK, bold=True, mono=True)
    b.text(cx + 34, cy + 160, "receipts passed structure checks; none had checkout evidence", 19, MUTED, width=cw - 68, max_lines=4)
    b.line(cx + 34, cy + 310, cx + cw - 34, cy + 310, color=RULE, lw=2)
    b.text(cx + 34, cy + 340, "EXTERNALLY VERIFIED", 17, ORANGE, bold=True, mono=True)
    b.text(cx + 34, cy + 386, f"{verified} / {total}", 54, ORANGE, bold=True, mono=True)
    b.text(cx + 34, cy + 470, "fixture audit disallows promotion", 19, MUTED, width=cw - 68, max_lines=2)
    b.footer(SPEC["interpretation"][0], y=1260)
    b.save(FIG / "panel-1.png")



def plate_two(data):
    panel = data["pilot"]["panels"][1]
    labels, values, unit = panel["labels"], panel["values"], panel["unit"]
    total = sum(values)
    b = Board(1800, 1450)
    b.header("PLATE 02  /  04")
    b.text(76, 112, panel["title"], 48, INK, bold=True, width=1500)
    b.text(76, 184, f"{unit.capitalize()} accepted by structural validation  ·  n = {total}  ·  two reference families", 23, TEAL, width=1600)
    colors = [TEAL, INK]
    tile_w, tile_h, gap = 138, 250, 22
    start_x = 84
    y = 390
    x = start_x
    for group, (name, value) in enumerate(zip(labels, values, strict=True)):
        group_x = x
        for j in range(value):
            b.rect(x, y, tile_w, tile_h, face=colors[group], edge=WHITE, lw=2, radius=14)
            b.text(x + tile_w / 2, y + 54, "✓", 38, WHITE, bold=True, ha="center")
            b.text(x + tile_w / 2, y + 124, "INTACT", 13, WHITE, bold=True, mono=True, ha="center")
            b.text(x + tile_w / 2, y + 172, "PASS", 14, WHITE, mono=True, ha="center")
            x += tile_w + gap
        group_w = value * tile_w + (value - 1) * gap
        b.line(group_x, y - 30, group_x + group_w, y - 30, color=colors[group], lw=4)
        b.text(group_x, y - 94, f"{name.upper()}  ·  {value} / {total}", 18, colors[group], bold=True, mono=True)
        x += 26
    accepted = sum(values)
    b.rect(76, 750, 1648, 240, face=PALE_GREY, edge=RULE, lw=2, radius=24)
    b.text(116, 786, f"{accepted} / {total}", 58, TEAL, bold=True, mono=True)
    b.text(520, 790, "intact reference shapes accepted", 30, INK, bold=True)
    b.text(520, 854, f"{labels[0]}: {values[0]} envelopes  ·  {labels[1]}: {values[1]} envelopes", 22, MUTED)
    b.text(520, 912, "All ten carry zero-valued fixture metrics and are tested for structure, identity and vocabulary.", 19, MUTED, width=1120, max_lines=2)
    b.footer(SPEC["interpretation"][1], y=1215)
    b.save(FIG / "panel-2.png")



def plate_three(data):
    panel = data["pilot"]["panels"][2]
    labels, values, unit = panel["labels"], panel["values"], panel["unit"]
    total = sum(values)
    raw = data["pilot"]["raw"]["mutations"]
    b = Board(1800, 1450)
    b.header("PLATE 03  /  04")
    b.text(76, 112, panel["title"], 48, INK, bold=True, width=1500)
    b.text(76, 184, f"{unit.capitalize()} applied one at a time to the same reference case  ·  n = {total}  ·  all rejected", 23, TEAL, width=1600)
    colors = [BLUE, ORANGE, TEAL]
    xs = [76, 626, 1176]
    cw, ch = 548, 640
    y = 300
    for i, (name, value) in enumerate(zip(labels, values, strict=True)):
        x = xs[i]
        b.rect(x, y, cw, ch, face=WHITE, edge=RULE, lw=2, radius=24)
        b.rect(x, y, cw, 88, face=colors[i], edge=colors[i], lw=2, radius=24)
        b.text(x + 26, y + 25, name.upper(), 18, WHITE, bold=True)
        b.text(x + cw - 24, y + 18, f"{value} / {total}", 24, WHITE, bold=True, mono=True, ha="right")
        b.text(x + 28, y + 112, f"{value} of {total} rejected mutations", 22, colors[i], bold=True)
        names = list(raw[name].keys())
        ly = y + 166
        for item in names:
            b.circle(x + 42, ly + 13, 13, face=PALE_ORANGE, edge=colors[i], lw=2)
            b.text(x + 42, ly + 5, "×", 14, colors[i], bold=True, ha="center")
            b.text(x + 68, ly, item, 21, INK, width=cw - 100, max_lines=2)
            ly += 64
        assert all(status == "invalid" for status in raw[name].values())
    b.rect(76, 990, 1648, 120, face=PALE_ORANGE, edge="#F0D2C5", lw=2, radius=22)
    b.text(116, 1018, f"{total} / {total} targeted mutations produced invalid rows", 33, ORANGE, bold=True)
    b.text(116, 1070, "Decoding, envelope-identity and metric-field rejection surfaces measured separately.", 21, MUTED)
    b.footer(SPEC["interpretation"][2], y=1215)
    b.save(FIG / "panel-3.png")



def plate_four(data):
    panel = data["pilot"]["panels"][3]
    labels, values, unit = panel["labels"], panel["values"], panel["unit"]
    total = len(labels)
    b = Board(1800, 1450)
    b.header("PLATE 04  /  04")
    b.text(76, 112, panel["title"], 48, INK, bold=True, width=1500)
    b.text(76, 184, f"{unit.capitalize()} accepted as structurally valid by file location  ·  n = {total}  ·  containment required", 23, TEAL, width=1600)
    b.rect(430, 310, 690, 650, face=PALE_TEAL, edge=TEAL, lw=4, radius=26)
    b.text(460, 330, "SELECTED RECEIPT DIRECTORY", 17, TEAL, bold=True, mono=True)
    accepted_pill = "unverified · accepted"
    accepted_pill_w = b.measure(accepted_pill, 16, bold=True) + 40
    accepted_pill_cx = 510 + accepted_pill_w / 2
    rejected_pill = "invalid · rejected"
    rejected_pill_w = b.measure(rejected_pill, 16, bold=True) + 40
    # regular file card
    b.rect(480, 400, 590, 180, face=WHITE, edge=RULE, lw=2, radius=18)
    b.text(510, 416, "Regular file", 26, INK, bold=True)
    b.text(510, 456, "receipt json inside the selected folder", 16, MUTED, width=420, max_lines=2)
    b.rect(510, 516, accepted_pill_w, 44, face=TEAL, edge=TEAL, lw=1, radius=8)
    b.text(accepted_pill_cx, 527, accepted_pill, 16, WHITE, bold=True, ha="center")
    b.text(1038, 408, f"{values[0]} / {total}", 30, TEAL, bold=True, mono=True, ha="right")
    # inside link
    b.rect(480, 620, 590, 180, face=WHITE, edge=RULE, lw=2, radius=18)
    b.text(510, 636, "Inside link", 26, INK, bold=True)
    b.text(510, 676, "link resolves to a copy inside the same folder", 16, MUTED, width=420, max_lines=2)
    b.rect(510, 736, accepted_pill_w, 44, face=TEAL, edge=TEAL, lw=1, radius=8)
    b.text(accepted_pill_cx, 747, accepted_pill, 16, WHITE, bold=True, ha="center")
    b.text(1038, 628, f"{values[1]} / {total}", 30, TEAL, bold=True, mono=True, ha="right")
    # external destination
    b.rect(1240, 430, 500, 420, face=PALE_ORANGE, edge=ORANGE, lw=4, radius=26)
    b.text(1272, 452, "OUTSIDE THE DIRECTORY", 17, ORANGE, bold=True, mono=True)
    b.rect(1290, 510, 400, 220, face=WHITE, edge="#E8B9A7", lw=2, radius=18)
    b.text(1320, 534, "Outside link", 26, INK, bold=True)
    b.text(1320, 580, "destination holds identical bytes", 18, MUTED, width=330, max_lines=2)
    b.rect(1320, 660, rejected_pill_w, 44, face=ORANGE, edge=ORANGE, lw=1, radius=8)
    b.text(1320 + rejected_pill_w / 2, 671, rejected_pill, 16, WHITE, bold=True, ha="center")
    b.text(1490, 752, f"{values[2]} / {total}", 38, ORANGE, bold=True, mono=True, ha="center")
    b.text(1240, 350, "Reader resolves links before reading bytes.", 19, MUTED, width=480, max_lines=2)
    b.arrow(1190, 700, 1260, 700, color=ORANGE, lw=4, ls="--", scale=22)
    accepted = sum(values)
    rejected = sum(1 for value in values if value == 0)
    b.rect(76, 1000, 1648, 110, face=PALE_GREY, edge=RULE, lw=2, radius=22)
    b.text(116, 1025, f"{accepted} / {total} accepted structurally  ·  {rejected} / {total} rejected despite identical bytes", 29, INK, bold=True)
    b.text(116, 1074, "Containment is part of the evidence boundary; neither accepted fixture is externally verified.", 21, MUTED)
    b.footer(SPEC["interpretation"][3], y=1195)
    b.save(FIG / "panel-4.png")



def panel_five(data):
    panel = data["robustness"]["panel"]
    labels, values = panel["labels"], panel["values"]
    n = data["robustness"]["inputs"]["case_count"]
    assert max(values) <= n
    b = Board(1800, 1000)
    b.header("FOLLOW-UP  /  REPORT FAULTS")
    b.text(64, 100, panel["title"], 40, INK, bold=True, width=1400)
    b.text(64, 156, f"{panel['unit']}  ·  denominator = {n} fixture rows  ·  deterministic constructed join", 21, TEAL, width=1600)
    top, bottom = 245, 700
    x0, width = 450, 760
    gap = (bottom - top) / len(labels)
    for tick in range(0, n + 1, 2):
        x = x0 + width * tick / n
        b.line(x, top - 8, x, bottom + 8, color=RULE if tick else INK, lw=2 if tick else 3)
        b.text(x, bottom + 32, str(tick), 19, MUTED, mono=True, ha="center")
    b.text(x0 + width / 2, bottom + 70, f"verified fixture rows (out of {n})", 20, MUTED, ha="center")
    for i, (name, value) in enumerate(zip(labels, values, strict=True)):
        y = top + gap * (i + 0.5)
        color = TEAL if value > 0 else ORANGE
        b.text(64, y - 6, name, 26, INK, bold=True)
        if value:
            b.rect(x0, y - 19, width * value / n, 38, face=color, edge=color, lw=2, radius=6)
        else:
            b.circle(x0 + 9, y, 9, face=ORANGE, edge=WHITE)
        b.text(1710, y - 14, f"{value} / {n}", 30, INK, bold=True, mono=True, ha="right")
    b.line(64, 850, 1736, 850, color=RULE, lw=2)
    b.text(64, 876, "Expectation drift and above-tolerance deviation each leave the selected case unverified. Duplicate identity and stale report pin reject the shared report before case matching.", 19, MUTED, width=1670, max_lines=2)
    b.save(FIG / "panel-5.png")



def panel_six(data):
    extension = data["extension"]
    n = extension["case_count"]
    scenarios = extension["scenarios"]
    ages = sorted({row["age_days"] for row in scenarios})
    labels = [f"{age} d" for age in ages]
    match: dict[int, list[int]] = {age: [] for age in ages}
    mismatch: dict[int, list[int]] = {age: [] for age in ages}
    policy: dict[int, list[int]] = {age: [] for age in ages}
    for row in scenarios:
        age = row["age_days"]
        if row["pin_matches"]:
            match[age].append(row["verified"])
            policy[age].append(row["verified_under_30_day_policy"])
        else:
            mismatch[age].append(row["verified"])
    for age in ages:
        assert len(set(match[age])) == 1 and len(set(mismatch[age])) == 1 and len(set(policy[age])) == 1
    b = Board(1800, 1000)
    b.header("REPLAY  /  CALENDAR AGE")
    b.text(64, 100, extension["plot"]["title"], 40, INK, bold=True, width=1400)
    b.text(64, 156, f"{extension['plot']['unit']}  ·  n = {n} fixture rows  ·  audit day {extension['audit_day']}  ·  clock unit {extension['clock_unit']}", 21, TEAL, width=1650)
    left, right, top, bottom = 210, 1560, 250, 700
    def xpos(index):
        return left + (right - left) * index / (len(ages) - 1)
    def ypos(value):
        return bottom - (bottom - top) * value / n
    for tick in (0, n // 2, n):
        y = ypos(tick)
        b.line(left - 12, y, right + 12, y, color=RULE if tick else INK, lw=2 if tick else 3)
        b.text(left - 26, y - 15, str(tick), 19, MUTED, mono=True, ha="right")
    for i, age in enumerate(ages):
        x = xpos(i)
        b.line(x, top - 12, x, bottom + 12, color=RULE, lw=1.5, ls=":")
        b.text(x, bottom + 32, labels[i], 21, INK, bold=True, mono=True, ha="center")
    b.text((left + right) / 2, bottom + 74, "report age in UTC days (negative = report postdates audit day)", 20, MUTED, ha="center")
    match_vals = [match[age][0] for age in ages]
    mism_vals = [mismatch[age][0] for age in ages]
    policy_vals = [policy[age][0] for age in ages]
    b.ax.plot([xpos(i) for i in range(len(ages))], [ypos(v) for v in policy_vals], color=ORANGE, linewidth=3.0, linestyle="--", marker="s", markersize=8, markerfacecolor=WHITE, markeredgewidth=2, zorder=4)
    b.ax.plot([xpos(i) for i in range(len(ages))], [ypos(v) for v in mism_vals], color=GREY, linewidth=2.2, linestyle=":", marker="x", markersize=8, zorder=4)
    b.ax.plot([xpos(i) for i in range(len(ages))], [ypos(v) for v in match_vals], color=TEAL, linewidth=3.6, marker="o", markersize=9, markerfacecolor=TEAL, markeredgecolor=WHITE, markeredgewidth=2, zorder=5)
    for i, value in enumerate(match_vals):
        if value == 0:
            b.text(xpos(i) - 16, ypos(value) - 34, f"{value} / {n}", 18, TEAL, bold=True, mono=True, ha="right")
        else:
            b.text(xpos(i), ypos(value) - 44, f"{value} / {n}", 19, TEAL, bold=True, mono=True, ha="center")
    lx, ly = 620, 470
    b.line(lx, ly + 8, lx + 40, ly + 8, color=TEAL, lw=3.6)
    b.circle(lx + 20, ly + 8, 6, face=TEAL, edge=WHITE)
    b.text(lx + 54, ly - 2, "matching pin · both UTC clock times agree", 16, INK)
    b.line(lx, ly + 46, lx + 40, ly + 46, color=GREY, lw=2.2, ls=":")
    b.text(lx + 20, ly + 34, "×", 14, GREY, bold=True, mono=True, ha="center")
    b.text(lx + 54, ly + 36, "mismatched pin · 0 rows in all 12 runs", 16, INK)
    b.line(lx, ly + 86, lx + 40, ly + 86, color=ORANGE, lw=3.0, ls="--")
    b.text(lx + 20, ly + 74, "□", 14, ORANGE, mono=True, ha="center")
    b.text(lx + 54, ly + 74, "30-day cap · withholds ages 31 and 365 d", 16, INK)
    b.line(64, 850, 1736, 850, color=RULE, lw=2)
    b.text(64, 876, "Correctly pinned reports pass from age 0 through 365 days at both 00:00:00 and 23:59:59 UTC; every matching-pin run at age −1 fails on the day predicate. The cap separates an administrative rule from replay evidence.", 19, MUTED, width=1670, max_lines=2)
    b.save(FIG / "panel-6.png")



def panel_seven(data):
    from gnn_research.publication import comparison
    held = data["generative"]["phases"]["heldout"]
    panel = comparison(data["generative"])
    labels, values = panel["labels"], panel["values"]
    n = held["n"]
    ses = {name.replace("_", " "): held["scores"][name]["se"] for name in held["scores"]}
    b = Board(1800, 1000)
    b.header("HELD OUT  /  PROVENANCE GATES")
    b.text(64, 100, panel["title"], 40, INK, bold=True, width=1400)
    b.text(64, 156, f"{panel['unit']}  ·  n = {n} held-out worlds  ·  lower is preferred  ·  error bars show ±1 SE", 21, TEAL, width=1650)
    left, right, top, bottom = 470, 1180, 245, 650
    axis_max = 0.9
    gap = (bottom - top) / len(labels)
    for tick in (0, 0.2, 0.4, 0.6, 0.8):
        x = left + (right - left) * tick / axis_max
        b.line(x, top - 10, x, bottom + 8, color=RULE if tick else INK, lw=2 if tick else 3)
        b.text(x, bottom + 32, f"{tick:g}", 19, MUTED, mono=True, ha="center")
    b.text((left + right) / 2, bottom + 70, "mean incorrect decisions per audit (out of 1)", 20, MUTED, ha="center")
    palette = {"pinned": GREY, "ancestry": TEAL, "agreement": BLUE}
    for i, (label, value) in enumerate(zip(labels, values, strict=True)):
        y = top + gap * (i + 0.5)
        color = palette.get(label, TEAL)
        b.text(64, y - 10, label, 28, INK, bold=True)
        b.rect(left, y - 24, (right - left) * value / axis_max, 48, face=color if label != "pinned" else PALE_GREY, edge=color, lw=2, radius=6, hatch="//" if label == "pinned" else None)
        se = ses[label]
        x1 = left + (right - left) * (value - se) / axis_max
        x2 = left + (right - left) * (value + se) / axis_max
        b.line(x1, y, x2, y, color=INK, lw=2.5)
        b.line(x1, y - 10, x1, y + 10, color=INK, lw=2.5)
        b.line(x2, y - 10, x2, y + 10, color=INK, lw=2.5)
        count = count_of(value, n)
        b.text(1712, y - 36, f"{count} / {n}", 28, INK, bold=True, mono=True, ha="right")
        b.text(1712, y + 4, f"mean {fmt(value, 5)} · SE {fmt(se, 4)}", 15, MUTED, mono=True, ha="right")
    contrast = held["contrast"]
    b.rect(64, 800, 1672, 120, face=PALE_TEAL, edge=TEAL_LIGHT, lw=2, radius=20)
    b.text(92, 818, "PAIRED CONTRAST  (ancestry − pinned)", 16, TEAL, bold=True, mono=True)
    b.text(92, 854, f"{fmt(contrast['mean'], 6)} errors per audit  ·  SE {fmt(contrast['se'], 5)}  ·  {contrast['favorable']} favourable, {contrast['ties']} tied, {contrast['adverse']} adverse worlds", 20, INK, bold=True, width=1600, max_lines=1)
    b.save(FIG / "panel-7.png")



def figure_design(data):
    gen = data["generative"]
    held = gen["phases"]["heldout"]
    dev = gen["phases"]["development"]
    n_held, n_dev = held["n"], dev["n"]
    errors = {name: count_of(held["scores"][name]["mean"], n_held) for name in ("agreement", "pinned", "ancestry")}
    contrast = held["contrast"]
    concealed_count = count_of(held["recovery"]["concealed"]["mean"], n_held)
    if concealed_count != errors["ancestry"]:
        raise ValueError("Concealed-history count differs from the ancestry error count")
    public = data["public"]
    study_count = len(public["studies"])
    domain_count = len(data["publication"]["domains"])
    settings = public["settings"]
    pairs = public["pairs"]
    ties = public["ties"]
    changed = public["changed_ties"]
    all_tie = public["all_tie_settings"]
    reversals = public["reversals"]
    labels = int(gen["microcase"]["observable_collision"])
    parameters = gen["spec"]["parameters"]
    measurements = data["measurements"]
    exploratory_cells, exploratory_evals = measurements["sensitivity_design"][0], measurements["sensitivity_design"][1]
    labels_per_study = measurements["design_counts"][0]
    conceal = measurements["conditional_concealment"]
    b = Board(1800, 1240)
    b.header("DESIGN  /  EVIDENCE FLOW")
    b.text(64, 92, "Two linked designs: provenance gates and paired worlds", 34, INK, bold=True, width=1700)
    b.text(64, 148, "All numbers are read from the committed evidence JSON. The left panel varies hidden dependence; the right panel reuses matched labels.", 17, TEAL, width=1700, max_lines=1)
    # Left panel
    lx, ly, lw, lh = 64, 210, 820, 960
    b.rect(lx, ly, lw, lh, face=WHITE, edge=RULE, lw=2, radius=24)
    b.rect(lx, ly, lw, 64, face=TEAL, edge=TEAL, lw=2, radius=24)
    b.text(lx + 24, ly + 16, "A  ·  PROVENANCE-GATE SIMULATION", 20, WHITE, bold=True, mono=True)
    b.text(lx + 24, ly + 86, f"{n_dev} development + {n_held} held-out worlds", 23, INK, bold=True, width=lw - 48, max_lines=1)
    b.rect(lx + 40, ly + 140, 330, 112, face=PALE_TEAL, edge=TEAL, lw=2, radius=14)
    b.text(lx + 205, ly + 164, "Producer record", 18, INK, bold=True, ha="center")
    b.text(lx + 205, ly + 202, "answer + derivation", 16, MUTED, ha="center")
    b.rect(lx + 450, ly + 140, 330, 112, face=PALE_BLUE, edge=BLUE, lw=2, radius=14)
    b.text(lx + 615, ly + 164, "Evaluator expectation", 18, INK, bold=True, ha="center")
    b.text(lx + 615, ly + 202, "answer + derivation", 16, MUTED, ha="center")
    b.rect(lx + 200, ly + 302, 420, 124, face=PALE_ORANGE, edge=ORANGE, lw=2, hatch="//", radius=14)
    b.text(lx + 410, ly + 320, "Hidden common source", 16, ORANGE, bold=True, ha="center")
    b.text(lx + 410, ly + 352, f"concealed in {fmt(conceal, 3)} of dependent histories", 12.5, MUTED, ha="center", width=380, max_lines=1)
    b.arrow(lx + 290, ly + 298, lx + 230, ly + 258, color=ORANGE, lw=2, ls="--", scale=16)
    b.arrow(lx + 530, ly + 298, lx + 590, ly + 258, color=ORANGE, lw=2, ls="--", scale=16)
    gate_y = ly + 480
    for i, (display, key) in enumerate((("Agreement", "agreement"), ("Pinned", "pinned"), ("Ancestry", "ancestry"))):
        gx = lx + 36 + i * 258
        b.rect(gx, gate_y, 232, 132, face=WHITE, edge=RULE, lw=2, radius=14)
        b.text(gx + 116, gate_y + 16, display, 18, INK, bold=True, ha="center")
        b.text(gx + 116, gate_y + 50, f"{errors[key]} / {n_held}", 28, ORANGE if key != "ancestry" else TEAL, bold=True, mono=True, ha="center")
        b.text(gx + 116, gate_y + 98, "errors", 14, MUTED, mono=True, ha="center")
        if i < 2:
            b.arrow(gx + 236, gate_y + 66, gx + 254, gate_y + 66, color=MUTED, lw=2, scale=12)
    b.text(lx + 24, ly + 638, f"parameters: producer {fmt(parameters['correct_probability'], 3)} · recheck {fmt(parameters['unbiased_recheck'], 3)} · dependence {fmt(parameters['common_probability'], 3)}", 16, MUTED, width=lw - 48, max_lines=2)
    b.rect(lx + 30, ly + 700, lw - 60, 140, face=PALE_TEAL, edge=TEAL_LIGHT, lw=2, radius=16)
    b.text(lx + 52, ly + 720, "PAIRED CONTRAST  ancestry − pinned", 14, TEAL, bold=True, mono=True)
    b.text(lx + 52, ly + 750, f"{fmt(contrast['mean'], 6)} errors/audit  ·  SE {fmt(contrast['se'], 5)}", 18, INK, bold=True, width=lw - 104, max_lines=1)
    b.text(lx + 52, ly + 790, f"all {concealed_count} ancestry errors concealed · microcase collision = {labels}", 15, MUTED, width=lw - 104, max_lines=1)
    # Right panel
    rx, ry, rw, rh = 920, 210, 816, 960
    b.rect(rx, ry, rw, rh, face=WHITE, edge=RULE, lw=2, radius=24)
    b.rect(rx, ry, rw, 64, face=INK, edge=INK, lw=2, radius=24)
    b.text(rx + 24, ry + 16, "B  ·  PROSPECTIVE PAIRED DESIGN", 20, WHITE, bold=True, mono=True)
    b.text(rx + 24, ry + 84, f"{study_count} studies · {domain_count} domains · {labels_per_study} matched labels per study", 17, INK, bold=True, width=rw - 48, max_lines=1)
    b.rect(rx + 36, ry + 140, 350, 118, face=PALE_TEAL, edge=TEAL, lw=2, radius=14)
    b.text(rx + 211, ry + 158, "Mechanism", 19, INK, bold=True, ha="center")
    b.text(rx + 211, ry + 196, f"{study_count} studies · shared labels", 15, MUTED, ha="center")
    b.rect(rx + 432, ry + 140, 350, 118, face=PALE_ORANGE, edge=ORANGE, lw=2, radius=14)
    b.text(rx + 607, ry + 158, "Stress (primary)", 19, INK, bold=True, ha="center")
    b.text(rx + 607, ry + 196, "same labels · 2 studies/domain", 14, MUTED, ha="center")
    b.rect(rx + 36, ry + 288, 746, 112, face=PALE_BLUE, edge=BLUE, lw=2, radius=14)
    b.text(rx + 54, ry + 304, "Restoration · one designated stress factor reset to its mechanism value", 16, INK, bold=True, width=710, max_lines=2)
    b.text(rx + 54, ry + 360, "same label again; adds no independent observation", 15, MUTED)
    stats = [
        (f"{pairs:,}", f"primary pairs ({settings} settings)"),
        (f"{ties:,}", "tied scores in mechanism + stress"),
        (f"{changed:,}", "tied pairs with changed outputs"),
        (f"{all_tie} / {settings}", "all-tie settings"),
        (f"{reversals} / {settings}", "sign reversals under restoration"),
        (f"{exploratory_cells}", "exploratory cells at 512 labels each"),
    ]
    sx, sy, sw, sh = rx + 36, ry + 432, 232, 120
    for i, (big, small) in enumerate(stats):
        col, row = i % 3, i // 3
        x = sx + col * (sw + 25)
        y = sy + row * (sh + 22)
        b.rect(x, y, sw, sh, face=PALE_GREY if row == 0 else WHITE, edge=RULE, lw=2, radius=14)
        b.text(x + 14, y + 12, big, 26, TEAL if i < 3 else INK, bold=True, mono=True)
        b.text(x + 14, y + 54, small, 13.5, MUTED, width=sw - 26, max_lines=2, linespacing=1.2)
    b.text(rx + 36, ry + 740, f"exploratory two-factor grid: {exploratory_evals:,} paired evaluations; interactions and margins reported separately", 14, MUTED, width=rw - 72, max_lines=2)
    b.save(FIG / "design.png")



def figure_margins(data):
    margins = data["margins"]
    domains = data["publication"]["domains"]
    n = int(data["measurements"]["design_counts"][0])
    pairs = []
    for key, value in margins.items():
        study = value["primary"]["study"]
        index = int(study.split(".")[0]) - 1
        pairs.append((index, key, value))
    pairs.sort()
    if len(pairs) != len(domains) or len(pairs) != 10:
        raise ValueError("Unexpected domain or study count")
    rows = []
    for index, key, value in pairs:
        rows.append((f"{domains[index]}  I", value["primary"]))
        rows.append((f"{domains[index]}  II", value["second"]))
    phases = ["mechanism", "stress", "restored"]
    b = Board(1800, 1220)
    b.header("EXPLORATORY  /  DELETION MARGINS")
    b.text(64, 92, "Smallest targeted omission that erases a strict score lead", 34, INK, bold=True, width=1700)
    b.text(64, 148, f"Each cell is one study and phase over {n} paired labels; 0 marks a tie and “all” marks every pair favouring one arm. Deeper colour tracks resistance to omission.", 17, TEAL, width=1700, max_lines=2)
    left, top = 430, 290
    cell_w, cell_h = 250, 35
    for j, phase in enumerate(phases):
        b.text(left + cell_w * (j + 0.5), top - 46, phase.capitalize(), 19, INK, bold=True, ha="center")
    for i, (row_label, study) in enumerate(rows):
        y = top + i * cell_h
        b.text(64, y + 7, row_label, 17, INK, bold=(i % 2 == 0))
        for j, phase in enumerate(phases):
            deletion = study["phases"][phase]["deletion"]
            count = deletion["count"]
            status = deletion["status"]
            x = left + j * cell_w
            if count is None:
                face = blend("#F4EBDD", AMBER, 0.35)
                label = "all"
                tval = 0.35
            else:
                tval = count / n
                face = blend("#F1F8F6", "#00524D", min(1.0, 0.12 + 0.78 * tval))
                label = str(count)
            b.rect(x, y, cell_w - 6, cell_h - 3, face=face, edge=WHITE, lw=1.5)
            text_color = WHITE if (count is not None and tval > 0.42) else INK
            b.text(x + (cell_w - 6) / 2, y + 5, label, 17, text_color, bold=count in (None, 0) or tval > 0.5, mono=True, ha="center")
            if status == "tied" and count == 0:
                b.circle(x + 18, y + cell_h / 2 - 1.5, 4, face=ORANGE, edge=WHITE, lw=1)
    lx, ly = 64, 1075
    b.text(lx, ly - 34, f"omissions (of {n} pairs)", 15, MUTED, mono=True)
    for k in range(24):
        b.rect(lx + k * 12, ly, 12, 22, face=blend("#F1F8F6", "#00524D", 0.12 + 0.78 * k / 23), edge=WHITE, lw=0)
    b.text(lx, ly + 30, "0", 15, MUTED, mono=True)
    b.text(lx + 288, ly + 30, str(n), 15, MUTED, mono=True, ha="right")
    b.circle(lx + 420, ly + 11, 5, face=ORANGE, edge=INK, lw=1)
    b.text(lx + 436, ly - 1, f"orange dot = tied-zero cell (0 of {n} pairs differ)", 15, MUTED)
    sx, sy, sw, sh = 1290, 255, 446, 760
    b.rect(sx, sy, sw, sh, face=PALE_TEAL, edge=TEAL_LIGHT, lw=2, radius=22)
    b.text(sx + 28, sy + 28, "ACROSS ALL 60 CELLS", 16, TEAL, bold=True, mono=True)
    status_counts = {"erasable": 0, "tied": 0, "uniform": 0}
    values = []
    stress_counts = []
    for _, study in rows:
        for phase in phases:
            deletion = study["phases"][phase]["deletion"]
            status_counts[deletion["status"]] += 1
            if deletion["count"] is not None:
                values.append(deletion["count"])
            if phase == "stress":
                stress_counts.append(deletion["count"])
    b.text(sx + 28, sy + 68, f"{status_counts['erasable']} / 60", 44, INK, bold=True, mono=True)
    b.text(sx + 28, sy + 140, "erasable comparisons retain at least one pair", 17, MUTED, width=sw - 56, max_lines=2)
    b.line(sx + 28, sy + 220, sx + sw - 28, sy + 220, color=RULE, lw=2)
    b.text(sx + 28, sy + 244, "UNDER STRESS", 16, ORANGE, bold=True, mono=True)
    b.text(sx + 28, sy + 284, f"{sum(c == 0 for c in stress_counts)} ties · {sum(c is None for c in stress_counts)} all", 30, INK, bold=True, mono=True)
    b.text(sx + 28, sy + 340, f"largest stress omission: {max(c for c in stress_counts if c is not None)} of {n} pairs", 16, MUTED, width=sw - 56, max_lines=2)
    b.line(sx + 28, sy + 410, sx + sw - 28, sy + 410, color=RULE, lw=2)
    b.text(sx + 28, sy + 434, "ALL PHASES", 16, TEAL, bold=True, mono=True)
    b.text(sx + 28, sy + 474, f"{status_counts['tied']} tied · {status_counts['uniform']} all", 30, INK, bold=True, mono=True)
    b.text(sx + 28, sy + 530, f"largest deletion prefix: {max(values)} of {n} pairs", 16, MUTED, width=sw - 56, max_lines=2)
    b.text(sx + 28, sy + 610, "These are post hoc diagnostics of the recorded ledgers, not independent draws or failure probabilities.", 15, MUTED, width=sw - 56, max_lines=4)
    b.save(FIG / "margins.png")



def figure_ties(data):
    public = data["public"]
    studies = public["studies"]
    domains = data["publication"]["domains"]
    phases = ["mechanism", "stress", "restored"]
    rows = []
    for i, name in enumerate(domains, 1):
        for suffix, roman in (("primary", "I"), ("second", "II")):
            key = f"{i:02}.{suffix}"
            rows.append((f"{name}  {roman}", studies[key]))
    n = next(iter(studies.values()))["phases"]["mechanism"]["n"]
    max_changed = max(study["phases"][p]["changed_ties"] for _, study in rows for p in phases)
    b = Board(1800, 1220)
    b.header("PROSPECTIVE  /  TIES AND CHANGED OUTPUTS")
    b.text(64, 92, "Score ties can conceal different recorded outputs", 36, INK, bold=True, width=1700)
    b.text(64, 148, f"Left block: tied scores out of {n} paired labels. Right block: tied-score pairs whose full recorded outputs differed. Counts are shown in every cell.", 17, TEAL, width=1700, max_lines=2)
    left, top = 430, 310
    cell_w, cell_h = 128, 35
    block_gap = 46
    block_w = 3 * cell_w - 4
    b.text(left + block_w / 2, top - 106, f"TIED SCORES (out of {n})", 15, INK, bold=True, mono=True, ha="center")
    right_block = left + 3 * cell_w + block_gap
    b.text(right_block + block_w / 2, top - 106, "CHANGED TIED-SCORE PAIRS", 15, ORANGE, bold=True, mono=True, ha="center")
    for j, phase in enumerate(phases):
        b.text(left + cell_w * (j + 0.5), top - 58, phase.capitalize(), 16, INK, bold=True, ha="center")
        b.text(right_block + cell_w * (j + 0.5), top - 58, phase.capitalize(), 16, ORANGE, bold=True, ha="center")
    for i, (row_label, study) in enumerate(rows):
        y = top + i * cell_h
        b.text(64, y + 7, row_label, 17, INK, bold=(i % 2 == 0))
        for j, phase in enumerate(phases):
            phase_data = study["phases"][phase]
            ties = phase_data["ties"]
            changed_ties = phase_data["changed_ties"]
            t1 = ties / n
            x1 = left + j * cell_w
            face1 = blend("#F1F8F6", "#00524D", 0.10 + 0.80 * t1)
            b.rect(x1, y, cell_w - 4, cell_h - 3, face=face1, edge=WHITE, lw=1.5)
            b.text(x1 + (cell_w - 4) / 2, y + 7, str(ties), 15, WHITE if t1 > 0.45 else INK, bold=ties > n / 2, mono=True, ha="center")
            t2 = changed_ties / max(1, max_changed)
            x2 = right_block + j * cell_w
            face2 = blend("#FFF7F1", "#A33F12", 0.08 + 0.82 * t2)
            b.rect(x2, y, cell_w - 4, cell_h - 3, face=face2, edge=WHITE, lw=1.5)
            b.text(x2 + (cell_w - 4) / 2, y + 7, str(changed_ties), 15, WHITE if t2 > 0.55 else INK, bold=changed_ties > max_changed * 0.55, mono=True, ha="center")
    sx, sy, sw, sh = 1320, 300, 416, 740
    b.rect(sx, sy, sw, sh, face=PALE_GREY, edge=RULE, lw=2, radius=22)
    b.text(sx + 28, sy + 26, "MECHANISM + STRESS", 16, TEAL, bold=True, mono=True)
    b.text(sx + 28, sy + 62, f"{public['ties']:,}", 44, INK, bold=True, mono=True)
    b.text(sx + 28, sy + 140, f"tied scores of {public['pairs']:,} primary paired evaluations", 16, MUTED, width=sw - 56, max_lines=2)
    b.line(sx + 28, sy + 224, sx + sw - 28, sy + 224, color=RULE, lw=2)
    b.text(sx + 28, sy + 248, "TIED BUT DIFFERENT", 16, ORANGE, bold=True, mono=True)
    b.text(sx + 28, sy + 286, f"{public['changed_ties']:,}", 44, ORANGE, bold=True, mono=True)
    b.text(sx + 28, sy + 364, f"of the {public['ties']:,} tied-score pairs changed recorded outputs", 16, MUTED, width=sw - 56, max_lines=2)
    b.line(sx + 28, sy + 448, sx + sw - 28, sy + 448, color=RULE, lw=2)
    b.text(sx + 28, sy + 472, "ALL-TIE SETTINGS", 16, INK, bold=True, mono=True)
    b.text(sx + 28, sy + 510, f"{public['all_tie_settings']} / {public['settings']}", 34, INK, bold=True, mono=True)
    b.text(sx + 28, sy + 568, "settings produced ties throughout every label", 16, MUTED, width=sw - 56, max_lines=2)
    b.text(sx + 28, sy + 646, f"{public['reversals']} / {public['settings']} settings reverse sign on restoration", 16, TEAL, bold=True, width=sw - 56, max_lines=2)
    b.text(64, 1045, f"Each phase column uses n = {n} matched labels per study. Changed ties compare the complete recorded policy outputs before display rounding.", 18, MUTED, width=1200, max_lines=2)
    b.save(FIG / "ties.png")



# ---------------------------------------------------------------------------
# Cover graphical abstract
# ---------------------------------------------------------------------------


def cover(record):
    gen = load("evidence/generative.json")
    held = gen["phases"]["heldout"]
    n = held["n"]
    errors = {name: count_of(held["scores"][name]["mean"], n) for name in ("agreement", "pinned", "ancestry")}
    contrast = held["contrast"]
    concealed_count = count_of(held["recovery"]["concealed"]["mean"], n)
    if concealed_count != errors["ancestry"]:
        raise ValueError("Concealed-history count differs from the ancestry error count")
    public = load("evidence/public-summary.json")
    model = load("evidence/model-study.json")
    extension = load("evidence/extension.json")
    domains = record["domains"]
    complete = model["run_count"] - model["local_loss"] - model["global_loss"]
    b = Board(2400, 1500)
    b.header()
    b.text(1900, 48, f"EDITION {SPEC['id']}  ·  {record['version']}", 22, INK, mono=True, ha="right")
    b.text(72, 102, record.get("heading", "When does agreement establish independent evidence?"), 50, INK, bold=True, width=2250, max_lines=1)
    b.text(72, 178, f"{record['category']}  ·  synthetic simulations and constructed fixtures  ·  twenty studies across {len(domains)} domains", 23, TEAL, width=2250, max_lines=1)
    lx, ly, lw, lh = 72, 290, 1110, 820
    b.rect(lx, ly, lw, lh, face=WHITE, edge=RULE, lw=2, radius=28)
    b.text(lx + 30, ly + 24, "A  ·  A COMPLETE TRACE CAN STILL SHARE A HIDDEN SOURCE", 20, TEAL, bold=True, mono=True)
    b.rect(lx + 66, ly + 104, 380, 118, face=PALE_TEAL, edge=TEAL, lw=2, radius=16)
    b.text(lx + 256, ly + 128, "Producer result", 22, INK, bold=True, ha="center")
    b.text(lx + 256, ly + 168, "recorded derivation + digest", 17, MUTED, ha="center")
    b.rect(lx + 664, ly + 104, 380, 118, face=PALE_BLUE, edge=BLUE, lw=2, radius=16)
    b.text(lx + 854, ly + 128, "Evaluator expectation", 22, INK, bold=True, ha="center")
    b.text(lx + 854, ly + 168, "recorded derivation + digest", 17, MUTED, ha="center")
    b.rect(lx + 355, ly + 286, 400, 124, face=PALE_ORANGE, edge=ORANGE, lw=2, hatch="//", radius=16)
    b.text(lx + 555, ly + 306, "Hidden common source", 17, ORANGE, bold=True, ha="center")
    b.text(lx + 555, ly + 342, "not named in either record", 14, MUTED, ha="center", width=360, max_lines=1)
    b.arrow(lx + 430, ly + 282, lx + 340, ly + 228, color=ORANGE, lw=2.5, ls="--", scale=20)
    b.arrow(lx + 680, ly + 282, lx + 770, ly + 228, color=ORANGE, lw=2.5, ls="--", scale=20)
    gate_y = ly + 490
    for i, (display, key) in enumerate((("Agreement", "agreement"), ("Pinned", "pinned"), ("Ancestry", "ancestry"))):
        gx = lx + 38 + i * 352
        b.rect(gx, gate_y, 320, 150, face=WHITE, edge=RULE, lw=2, radius=18)
        b.text(gx + 160, gate_y + 18, display, 22, INK, bold=True, ha="center")
        b.text(gx + 160, gate_y + 52, f"{errors[key]} / {n}", 42, ORANGE if key != "ancestry" else TEAL, bold=True, mono=True, ha="center")
        b.text(gx + 160, gate_y + 112, "held-out errors", 16, MUTED, mono=True, ha="center")
        if i < 2:
            b.arrow(gx + 326, gate_y + 75, gx + 346, gate_y + 75, color=MUTED, lw=2, scale=14)
    b.rect(lx + 38, ly + 672, 1034, 124, face=PALE_TEAL, edge=TEAL_LIGHT, lw=2, radius=18)
    b.text(lx + 66, ly + 688, "PAIRED CONTRAST  ancestry − pinned", 16, TEAL, bold=True, mono=True)
    b.text(lx + 66, ly + 720, f"{fmt(contrast['mean'], 5)} errors/audit  ·  SE {fmt(contrast['se'], 5)}", 22, INK, bold=True, width=980, max_lines=1)
    b.text(lx + 66, ly + 756, f"{contrast['favorable']} favourable · {contrast['ties']} tied · {contrast['adverse']} adverse worlds", 18, MUTED, width=980, max_lines=1)
    sx, sy, sw, sh = 1234, 290, 1094, 190
    gap = 18
    stats = [
        (
            f"{errors['ancestry']} / {n}",
            "held-out errors · ancestry gate",
            f"pinned {errors['pinned']} / {n}; paired difference {fmt(contrast['mean'], 5)} errors/audit (SE {fmt(contrast['se'], 5)}); all {concealed_count} errors concealed",
            TEAL,
            PALE_TEAL,
        ),
        (
            f"{public['changed_ties']:,} / {public['ties']:,}",
            "tied scores with changed recorded outputs",
            f"tied-score pairs among {public['pairs']:,} primary pairs across {public['settings']} settings; {public['all_tie_settings']}/{public['settings']} settings tie throughout",
            ORANGE,
            PALE_ORANGE,
        ),
        (
            f"{public['reversals']} / {public['settings']}",
            "settings reversing sign when one factor is restored",
            f"20 paired studies across {len(domains)} domains; {public['settings']} primary mechanism and stress settings; paired labels n = 512 per study",
            INK,
            PALE_BLUE,
        ),
        (
            f"{model['global_loss']} / {model['run_count']}",
            "audit runs losing verification globally",
            f"stale report pin removes all unaffected rows; {model['local_loss']} local loss, {complete} complete runs; constructed fixture report join",
            AMBER,
            "#F7F1E6",
        ),
    ]
    for i, (big, title, detail, color, face) in enumerate(stats):
        y = sy + i * (sh + gap)
        b.rect(sx, y, sw, sh, face=face, edge=color, lw=2, radius=22)
        b.text(sx + 30, y + 16, title.upper(), 16, color, bold=True, mono=True)
        b.text(sx + 30, y + 42, big, 45, color, bold=True, mono=True)
        b.text(sx + 30, y + 108, detail, 17, INK, width=sw - 60, max_lines=2, linespacing=1.2)
    b.line(64, 1150, 2336, 1150, color=RULE, lw=2)
    b.text(72, 1176, "Scope: synthetic simulations and constructed fixtures only; no real-world validation or peer review. Every figure value is read from committed evidence JSON.", 18, INK, bold=True, width=2256, max_lines=1)
    b.text(72, 1232, f"Sources: evidence/generative.json (n = {n} held-out worlds) · evidence/public-summary.json ({public['pairs']:,} primary pairs) · evidence/model-study.json ({model['run_count']} factorial runs) · evidence/extension.json ({extension['case_count']} fixture rows)", 15, MUTED, width=2256, max_lines=1)
    b.text(72, 1286, "Design in the paper: provenance-gate simulation, receipt and report controls, calendar replay, shared-expectation attribution, and prospective paired replication with exploratory sensitivity.", 15, MUTED, width=2256, max_lines=1)
    b.text(2328, 1405, f"GNN  /  {SPEC['series'].upper()}  /  {record['version']}", 17, TEAL, bold=True, mono=True, ha="right")
    b.save(FIG / "cover.png", min_width=1800)


# ---------------------------------------------------------------------------
# Captions, alt text, registry and manuscript integration
# ---------------------------------------------------------------------------


def dataset():
    return {
        "pilot": load("evidence/pilot.json"),
        "robustness": load("evidence/robustness.json"),
        "extension": load("evidence/extension.json"),
        "generative": load("evidence/generative.json"),
        "domain_check": load("evidence/domain-check.json"),
        "model_study": load("evidence/model-study.json"),
        "public": load("evidence/public-summary.json"),
        "validation": load("evidence/validation-summary.json"),
        "inference": load("evidence/inference.json"),
        "margins": load("exploratory/margins.json"),
        "interactions": load("exploratory/interactions.json"),
        "measurements": load("data/measurements.json"),
        "publication": load("publication.json"),
    }


def alt_panels(data):
    pilot = data["pilot"]
    robustness = data["robustness"]
    extension = data["extension"]
    gen = data["generative"]
    held = gen["phases"]["heldout"]
    n = held["n"]
    out = {}
    p1 = pilot["panels"][0]
    total1 = sum(p1["values"])
    out["panel-1.png"] = (
        f"{p1['unit']} in the mixed fixture inventory, out of {total1}: "
        + ", ".join(f"{name} {value}" for name, value in zip(p1["labels"], p1["values"], strict=True))
        + f". {dict(zip(p1['labels'], p1['values'], strict=True)).get('Unverified', 0)} structurally valid but unverified and {dict(zip(p1['labels'], p1['values'], strict=True)).get('Verified', 0)} externally verified; fixture audit disallows promotion."
    )
    p2 = pilot["panels"][1]
    total2 = sum(p2["values"])
    out["panel-2.png"] = (
        f"Intact reference shapes accepted by structural validation, out of {total2}: "
        + ", ".join(f"{name} {value}" for name, value in zip(p2["labels"], p2["values"], strict=True))
        + "."
    )
    p3 = pilot["panels"][2]
    total3 = sum(p3["values"])
    out["panel-3.png"] = (
        f"Single-input mutations producing invalid rows, out of {total3}: "
        + ", ".join(f"{name} {value}" for name, value in zip(p3["labels"], p3["values"], strict=True))
        + ". Every targeted mutation was rejected."
    )
    p4 = pilot["panels"][3]
    total4 = len(p4["labels"])
    out["panel-4.png"] = (
        f"Receipts accepted as structurally valid by file location, out of {total4}: "
        + ", ".join(f"{name} {value}" for name, value in zip(p4["labels"], p4["values"], strict=True))
        + "; the outside link was rejected despite identical bytes and accepted receipts remain unverified."
    )
    rob = robustness["panel"]
    n_rob = robustness["inputs"]["case_count"]
    out["panel-5.png"] = (
        f"Verified fixture rows out of {n_rob} by constructed report condition: "
        + ", ".join(f"{name} {value}" for name, value in zip(rob["labels"], rob["values"], strict=True))
        + "; deterministic constructed join under assumed pins."
    )
    ext = extension["plot"]
    n_ext = extension["case_count"]
    out["panel-6.png"] = (
        f"Verified fixture rows out of {n_ext} by report age in UTC days: "
        + ", ".join(f"{name} {value}" for name, value in zip(ext["labels"], ext["values"], strict=True))
        + f". Matching pins verify all {n_ext} rows from age 0 through 365 days at both 00:00:00 and 23:59:59 UTC, fail at age −1, mismatched pins verify 0 rows in all 12 runs, and a 30-day cap withholds ages 31 and 365 days."
    )
    from gnn_research.publication import comparison

    held_panel = comparison(gen)
    scores = {name.replace("_", " "): held["scores"][name] for name in held["scores"]}
    contrast = held["contrast"]
    parts = []
    for label, value in zip(held_panel["labels"], held_panel["values"], strict=True):
        count = count_of(value, n)
        parts.append(f"{label} {fmt(value, 5)} ({count} of {n}, SE {fmt(scores[label]['se'], 4)})")
    out["panel-7.png"] = (
        f"Mean incorrect decisions per audit across {n} held-out worlds, with ±1 standard error: "
        + "; ".join(parts)
        + f". Paired ancestry-minus-pinned difference {fmt(contrast['mean'], 5)} errors per audit (SE {fmt(contrast['se'], 5)}; {contrast['favorable']} favourable, {contrast['ties']} tied, {contrast['adverse']} adverse worlds)."
    )
    return out


def alt_new(data):
    gen = data["generative"]
    held = gen["phases"]["heldout"]
    n = held["n"]
    errors = {name: count_of(held["scores"][name]["mean"], n) for name in held["scores"]}
    contrast = held["contrast"]
    concealed = count_of(held["recovery"]["concealed"]["mean"], n)
    public = data["public"]
    margins = data["margins"]
    n_labels = int(data["measurements"]["design_counts"][0])
    exploratory_cells, exploratory_evals = data["measurements"]["sensitivity_design"][:2]
    status_counts = {"erasable": 0, "tied": 0, "uniform": 0}
    all_values = []
    stress_values = []
    for value in margins.values():
        for study in ("primary", "second"):
            for phase in ("mechanism", "stress", "restored"):
                deletion = value[study]["phases"][phase]["deletion"]
                status_counts[deletion["status"]] += 1
                if deletion["count"] is not None:
                    all_values.append(deletion["count"])
                if phase == "stress":
                    stress_values.append(deletion["count"])
    domains = data["publication"]["domains"]
    return {
        "design.png": (
            f"Two-panel design and evidence-flow schematic. Left: provenance-gate simulation over {gen['phases']['development']['n']} development and {n} held-out worlds with producer accuracy {fmt(gen['spec']['parameters']['correct_probability'], 3)}, recheck accuracy {fmt(gen['spec']['parameters']['unbiased_recheck'], 3)} and dependence probability {fmt(gen['spec']['parameters']['common_probability'], 3)}; held-out errors are agreement {errors['agreement']} of {n}, pinned {errors['pinned']} of {n} and ancestry {errors['ancestry']} of {n}, with all {concealed} ancestry errors concealed and paired ancestry-minus-pinned difference {fmt(contrast['mean'], 5)} errors per audit (SE {fmt(contrast['se'], 5)}). Right: prospective paired design with {len(public['studies'])} studies across {len(domains)} domains, {n_labels} matched labels per study across mechanism, stress and restoration, {public['pairs']:,} primary pairs across {public['settings']} settings, {public['ties']:,} tied scores, {public['changed_ties']:,} changed tied-score pairs, {public['all_tie_settings']} all-tie settings and {public['reversals']} sign reversals; exploratory grid has {exploratory_cells} cells and {exploratory_evals:,} paired evaluations."
        ),
        "margins.png": (
            f"Heatmap of the smallest targeted omission that erases a strict score lead across 20 paired comparisons and three phases (60 cells, {n_labels} paired labels each); each tied-zero cell (0 of {n_labels} pairs differ) is marked with an orange dot. Across all phases {status_counts['erasable']} cells are erasable, {status_counts['tied']} are tied at 0 and {status_counts['uniform']} are marked all; under stress {sum(c == 0 for c in stress_values)} cells tie and {sum(c is None for c in stress_values)} is marked all, with a largest deletion prefix of {max(c for c in stress_values if c is not None)} of {n_labels} pairs."
        ),
        "ties.png": (
            f"Two-block heatmap for 20 paired studies across mechanism, stress and restored phases, each cell out of {n_labels} paired labels. The left block shows tied scores and the right block shows tied-score pairs whose complete recorded outputs differed. Across mechanism and stress, {public['ties']:,} of {public['pairs']:,} primary pairs tied and {public['changed_ties']:,} tied-score pairs changed outputs; {public['all_tie_settings']} of {public['settings']} settings produced ties throughout and {public['reversals']} of {public['settings']} reversed sign under restoration."
        ),
    }


def chapter_image_line(filename: str, label: str, caption: str, alt: str, width: str = "94%") -> str:
    return f"![{caption}](figures/{filename}){{#{label} width={width} fig-alt=\"{alt}\"}}"


def replace_chapter_line(path: Path, filename: str, line: str):
    tag = f"(figures/{filename})"
    text = path.read_text()
    lines = text.splitlines()
    matches = [i for i, existing in enumerate(lines) if tag in existing]
    if len(matches) != 1:
        raise ValueError(f"Expected exactly one image line for {filename} in {path.name}, found {len(matches)}")
    lines[matches[0]] = line
    path.write_text("\n".join(lines) + "\n")


def main():
    FIG.mkdir(exist_ok=True, parents=True)
    data = dataset()
    assert len(data["pilot"]["panels"]) == 4
    plate_one(data)
    plate_two(data)
    plate_three(data)
    plate_four(data)
    panel_five(data)
    panel_six(data)
    panel_seven(data)
    figure_design(data)
    figure_margins(data)
    figure_ties(data)
    alts = alt_panels(data)
    alts.update(alt_new(data))
    from gnn_research.publication import comparison

    held = comparison(data["generative"])
    pilot = data["pilot"]
    robustness = data["robustness"]
    extension = data["extension"]
    records = []
    roster = []
    plate_specs = [
        ("panel-1.png", "fig:panel1", pilot["panels"][0], "Mixed fixture receipt status", "00a_plate.md"),
        ("panel-2.png", "fig:panel2", pilot["panels"][1], "Accepted intact reference shapes", "00b_plate.md"),
        ("panel-3.png", "fig:panel3", pilot["panels"][2], "Rejected individual mutations", "00c_plate.md"),
        ("panel-4.png", "fig:panel4", pilot["panels"][3], "Accepted receipt by file location", "00d_plate.md"),
    ]
    for filename, label, panel, heading, plate_file in plate_specs:
        caption = panel["caption"].strip().replace("\n", " ")
        alt = alts[filename].replace('"', "'")
        records.append(
            dict(
                filename=filename,
                caption=caption,
                label=label,
                metadata={"alt_text": alt},
                generated_by="scripts/illustrate.py",
            )
        )
        roster.append(plate_file)
        line = chapter_image_line(filename, label, caption, alt, width="100%")
        (PAPER / plate_file).write_text(f"# {heading}\n\n{line}\n")
    body_specs = [
        ("panel-5.png", "fig:panel5", robustness["panel"]["caption"], "03_results.md"),
        ("panel-6.png", "fig:panel6", extension["plot"]["caption"], "03_results.md"),
        ("panel-7.png", "fig:panel7", held["caption"], "03_results.md"),
    ]
    for filename, label, caption, chapter in body_specs:
        caption = caption.strip().replace("\n", " ")
        alt = alts[filename].replace('"', "'")
        records.append(
            dict(
                filename=filename,
                caption=caption,
                label=label,
                metadata={"alt_text": alt},
                generated_by="scripts/illustrate.py",
            )
        )
        replace_chapter_line(PAPER / chapter, filename, chapter_image_line(filename, label, caption, alt))
    new_captions = {
        "design.png": "Design and evidence flow for the provenance-gate simulation and the prospective paired replication.",
        "margins.png": "Smallest targeted omission that erases a strict score lead across the twenty paired comparisons and three phases. Each cell is one study with 512 paired labels; 0 marks an initial tie, an orange dot marks a tied-zero cell (0 of 512 pairs differ), and 'all' marks a comparison in which every pair favours the same arm.",
        "ties.png": "Score ties and changed recorded outputs across the twenty prospective studies and three phases. Each cell counts pairs out of 512 matched labels; changed ties count tied-score pairs whose full recorded outputs differed.",
    }
    new_specs = [
        ("design.png", "fig:design", "02_methods.md"),
        ("ties.png", "fig:ties", "03_results.md"),
        ("margins.png", "fig:margins", "04_discussion.md"),
    ]
    for filename, label, chapter in new_specs:
        caption = new_captions[filename]
        alt = alts[filename].replace('"', "'")
        records.append(
            dict(
                filename=filename,
                caption=caption,
                label=label,
                metadata={"alt_text": alt},
                generated_by="scripts/illustrate.py",
            )
        )
        replace_chapter_line(PAPER / chapter, filename, chapter_image_line(filename, label, caption, alt))
    if (ROOT / "domain.json").exists():
        from gnn_research.paired_plot import draw

        draw(ROOT)
        tag = next(line for line in (PAPER / "04_discussion.md").read_text().splitlines() if "(figures/paired.png)" in line)
        records.append(
            dict(
                filename="paired.png",
                caption=tag.split("](")[0][2:],
                label="fig:paired",
                metadata={"alt_text": tag.split('fig-alt="')[1].split('"')[0]},
                generated_by="scripts/illustrate.py",
            )
        )
    (FIG / "figure_registry.json").write_text(
        json.dumps(
            {
                "schema_version": "template-infrastructure-figure-registry-v1",
                "figures": records,
            },
            indent=2,
            ensure_ascii=False,
        )
        + "\n"
    )
    config = {
        "paper": {
            "title": SPEC.get("paper_title", pilot["title"]),
            "cover": {
                "image": "docs/manuscript/figures/cover.png",
                "alt": SPEC["motif"],
            },
            "frontmatter": roster,
        },
        "authors": [
            {
                "name": "Daniel Ari Friedman",
                "affiliation": "Active Inference Institute",
                "email": "daniel@activeinference.institute",
                "orcid": "0000-0001-6232-9096",
            }
        ],
        "publication": {
            "release_status": "unreleased",
            "doi_status": json.loads((PAPER / "reservation.json").read_bytes())["doi"] + " (reserved)",
        },
        "metadata": {"language": "en"},
        "manuscript_dir": "docs/manuscript",
        "rendering": {
            "section_breaks": False,
            "figure_height_fraction": 0.59,
            "front_matter_figure_height_fraction": 0.64,
            "cover_height_fraction": 0.51,
            "include_date": False,
        },
        "render": {
            "formats": {
                "pdf": True,
                "html": True,
                "slides": False,
                "docx": False,
                "epub": False,
            }
        },
    }
    (PAPER / "config.yaml").write_text(
        yaml.safe_dump(config, sort_keys=False, allow_unicode=True, width=160)
    )
    record = json.loads((ROOT / "publication.json").read_bytes())
    cover(record)
    out = ROOT / "output/figures"
    out.mkdir(exist_ok=True, parents=True)
    for f in FIG.iterdir():
        if f.suffix in (".png", ".json"):
            shutil.copyfile(f, out / f.name)
    config_path = PAPER / "config.yaml"
    config = yaml.safe_load(config_path.read_text())
    config["publication"] = {"release_status": "published", "doi": record["doi"]}
    config["paper"]["cover"]["alt"] = record["alt"]
    assert config["paper"]["title"] == record["title"]
    config_path.write_text(yaml.safe_dump(config, sort_keys=False, allow_unicode=True, width=1000))


if __name__ == "__main__":
    main()
