import argparse
import itertools
import json
import math
import re
from pathlib import Path

from matplotlib.font_manager import FontProperties
from matplotlib.mathtext import MathTextParser
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

root = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(
    description="Regenerate the two 2026 teaching layers and text editions."
)
parser.add_argument(
    "--font-dir",
    type=Path,
    default=Path("/usr/share/fonts/truetype/dejavu"),
    help="Folder containing DejaVuSans.ttf and DejaVuSans-Bold.ttf.",
)
font_dir = parser.parse_args().font_dir
for name, file in [("Regular", "DejaVuSans.ttf"), ("Bold", "DejaVuSans-Bold.ttf")]:
    pdfmetrics.registerFont(TTFont(name, str(font_dir / file)))
blue = (0.045, 0.24, 0.50)
green = (0, 0.40, 0.17)
grey = (0.25, 0.32, 0.37)
scales = {
    "5A": [0, 5],
    "5B": [0, 2, 5],
    "5C": [0, 2, 3, 5],
    "5D": [0, 2, 3, 4, 5],
    "10C": [0, 3, 7, 10],
    "10D": [0, 2, 5, 8, 10],
    "15D": [0, 3, 8, 12, 15],
}


def wrap(line, width, font, size):
    words = line.split()
    rows = []
    row = ""
    for word in words:
        nxt = (row + " " + word).strip()
        if row and pdfmetrics.stringWidth(nxt, font, size) > width:
            rows.append(row)
            row = word
        else:
            row = nxt
    if row:
        rows.append(row)
    return rows


def write(x, y, t, z=11, font="Regular", col=blue):
    c.setFont(font, z)
    c.setFillColorRGB(*col)
    c.drawString(x, H - y, t)


# Coordinates are in points from the top of the original A4 page. On a
# diagram or a short grid, start the scale beside the work it applies to.
MARK_X = 562
MARK_PITCH = 10 * mm
# (paper, marking group) -> (first baseline, last baseline)
MARK_RANGES = {
    (1, "2b(i)"): (124, 216),
    (1, "5a"): (126, 238),
    (1, "8b"): (513, 643),
    (1, "9d"): (408, 512),
    (1, "10a(i–ii)"): (518, 630),
    (2, "1a"): (545, 685),
    (2, "3a"): (232, 344),
    (2, "4a"): (220, 332),
    (2, "5a"): (151, 255),
    (2, "6b"): (625, 717),
    (2, "7a(i)"): (453, 557),
    (2, "7a(ii)"): (631, 727),
    (2, "7c(ii)"): (154, 238),
    (2, "8a"): (585, 697),
    (2, "8b(i–iii)"): (220, 324),
    (2, "9a"): (461, 601),
    (2, "10c(ii)"): (671, 721),
}


def mark_label(y, label, size):
    c.setFillColorRGB(*green)
    c.setFont("Bold", size)
    c.drawCentredString(MARK_X, H - y, str(label))


def draw_marks(paper, page, entries):
    mark_label(27, "Marks", 8.5)
    previous = 27
    for y, part, code, *_ in entries:
        if code == "-":  # another step within the preceding marking group
            continue
        scores = scales[code]
        top, bottom = MARK_RANGES.get((paper, part), (y, y + len(scores) * MARK_PITCH))
        # On the step-by-step page, stagger the choices between equation rows.
        offset = MARK_PITCH / 2 if (paper, page) == (1, 4) else 0
        pitch = (bottom - top) / len(scores)
        bottom += offset
        if pitch < 8 * mm or top - previous < 12 * mm or bottom > H - 68:
            raise ValueError(f"Check margin spacing on Paper {paper}, page {page}, {part}")
        mark_label(top, code, 10)
        for i, score in enumerate(scores, 1):
            mark_label(top + offset + pitch * i, score, 10)
        previous = bottom


math_parser = MathTextParser("path")


def typeset(x, y, content, size, align_equals=False):
    """Draw vector maths, preserving the bars on roots and fractions."""
    parsed = math_parser.parse(
        content, prop=FontProperties(size=size, math_fontfamily="stix")
    )
    if align_equals:
        x -= next(dx for _, _, char, dx, _ in parsed.glyphs if char == ord("="))
    if x + parsed.width > 529:
        raise ValueError(f"Working exceeds grid: {content}")
    c.setFillColorRGB(*blue)
    for font, z, char, dx, dy in parsed.glyphs:
        name = Path(font.fname).stem
        if name not in pdfmetrics.getRegisteredFontNames():
            pdfmetrics.registerFont(TTFont(name, font.fname))
        c.setFont(name, float(z))
        c.drawString(float(x + dx), float(H - y + dy), chr(char))
    for dx, dy, width, height in parsed.rects:
        c.rect(
            float(x + dx), float(H - y + dy), float(width), float(height),
            stroke=0, fill=1,
        )


def worked_steps(x, y, skill, lines, answer_line=None):
    """The layout and GitHub teaching notes use the same inline maths."""
    write(x, y, skill, 11.5, "Bold")
    for row in lines:
        step = re.fullmatch(r"(.+\.) (\$[^$]*=[^$]*\$)", row)
        if step:
            y += 10 * mm
            typeset(x, y, step[1], 11.25)
            typeset(374, y, step[2], 15, align_equals=True)
        elif answer_line and row.startswith("$p="):
            # The exam already prints "p =" and an answer line.
            typeset(*answer_line, "$" + row.removeprefix("$p="), 17)
        else:
            y += 5 * mm
            typeset(x, y, row, 10.6)


def dot(x, y, r=2, fill=True):
    c.setFillColorRGB(*(blue if fill else (1, 1, 1)))
    c.setStrokeColorRGB(*blue)
    c.circle(x, H - y, r, fill=1)


def line(a, b, dash=False, w=1.6):
    c.setStrokeColorRGB(*blue)
    c.setLineWidth(w)
    c.setDash([3, 3] if dash else [])
    c.line(a[0], H - a[1], b[0], H - b[1])
    c.setDash([])


def path(pts, w=1.65):
    for a, b in itertools.pairwise(pts):
        line(a, b, w=w)


def extras(k, n):
    if (k, n) == (1, 12):
        for x, t in [(213, "4³"), (337, "4⁻²"), (453, "4^(1/2)")]:
            write(x, 154, t, 12, "Bold")
        for x, y, t in [
            (150, 545, "12"),
            (256, 531, "64"),
            (390, 538, "1, 1/16"),
            (368, 598, "√2"),
            (268, 681, "√3"),
        ]:
            write(x, y, t, 14, "Bold")
    if (k, n) == (1, 22):
        write(366, 501, "✓", 17, "Bold")
    if (k, n) == (1, 24):
        for x, y, t in [
            (484, 307, "180"),
            (418, 341, "7"),
            (417, 376, "9"),
            (484, 376, "500"),
        ]:
            write(x, y, t, 11, "Bold")
        for j, val in enumerate([20, 40, 60, 80, 100, 80, 60, 40, 20]):
            write(132 + j * 28.3, 376, str(val), 9.2, "Bold")
    if (k, n) == (1, 27):
        path([(177, 329), (234, 273), (291, 245), (347, 302)])
        write(350, 288, "g(x) + 3", 10, "Bold")
        path([(172, 659), (201, 603), (258, 574), (273, 546)])
        write(180, 548, "h(x + 2)", 10, "Bold")
    if (k, n) == (1, 29):
        # Axes have equal spacing of 28.35 pt per mathematical unit.
        x0, y0, u = 342.1, 208.3, 28.35
        for a, b, y in [(2, 5, -1), (5, 6, 3)]:
            aa = (x0 + u * a, y0 - u * y)
            bb = (x0 + u * b, y0 - u * y)
            line(aa, bb)
            dot(*aa, 2.4, False)
            dot(*bb, 2.4, False)
    if (k, n) == (2, 4):
        for y, t in [(443, "63.5"), (476, "31"), (509, "12.5")]:
            write(348, y, t, 12, "Bold")
    if (k, n) == (2, 5):
        x, y, r = 396.6, 247.5, 125.0
        angle = -90
        for z, cat in [(126, "50–59"), (144, "60–69"), (54, "70–79"), (36, "80–89")]:
            rad = math.radians(angle)
            line((x, y), (x + r * math.cos(rad), y + r * math.sin(rad)), w=1.35)
            mid = math.radians(angle + z / 2)
            cx = x + 0.66 * r * math.cos(mid)
            cy = y + 0.66 * r * math.sin(mid)
            write(cx - 15, cy - 2, cat, 8.5, "Bold")
            write(cx - 14, cy + 11, str(z) + "°", 9.5)
            angle += z
    if (k, n) == (2, 8):
        a = (288.50, 168.81)
        b = (320.03, 434.34)
        dx = b[0] - a[0]
        dy = b[1] - a[1]
        tri = [(184.14, 281.87), (119.08, 399.56), (271.35, 314.40)]
        vs = []
        for x, y in tri:
            t = ((x - a[0]) * dx + (y - a[1]) * dy) / (dx * dx + dy * dy)
            foot = (a[0] + t * dx, a[1] + t * dy)
            v = (2 * foot[0] - x, 2 * foot[1] - y)
            vs.append(v)
            line((x, y), v, True, 0.8)
        path(vs + [vs[0]], 2)
        write(vs[0][0] + 5, vs[0][1], "t′", 12, "Bold")
    if (k, n) == (2, 10):
        write(156, 224, "No", 12, "Bold")
    if (k, n) == (2, 12):
        for x, t in [(135, "1"), (230, "2"), (326, "3")]:
            write(x, 469, t, 11, "Bold")
    if (k, n) == (2, 14):
        xs = [196 + j * (201.7 / 80) for j in range(81)]
        path(
            [
                (x, 586.83 - 140.08 * math.sin(math.pi * (x - 196) / 201.7) ** 2)
                for x in xs
            ],
            1.6,
        )
        write(345, 569, "y = sin²x", 10, "Bold")
    if (k, n) == (2, 19):
        write(164, 139, "60°", 13, "Bold")
    if (k, n) == (2, 20):
        x0, y0, dx, dy = 160.5, 409.8, 30.75, 8.83
        pt = lambda x, y: (x0 + (x - 7) * dx, y0 - y * dy)
        line(pt(19.85 / 2.35, 0), pt(17, 2.35 * 17 - 19.85))
        dot(*pt(13, 10.7))
        write(pt(13, 10.7)[0] + 5, pt(13, 10.7)[1] - 5, "P", 10, "Bold")
        line(pt(11, 0), pt(11, 6), True, 0.8)
        line(pt(7, 6), pt(11, 6), True, 0.8)
        write(182, 350, "6 kWh", 9, "Bold")
        write(162, 593, "0.80", 12, "Bold")
    if (k, n) == (2, 24):
        for x, y, t in [
            (326, 461, "Radii of the same circle."),
            (184, 526, "OP = OP"),
            (326, 526, "Common hypotenuse."),
            (174, 592, "∠PAO = ∠PBO = 90°"),
            (326, 592, "Each radius is perpendicular"),
            (326, 607, "to its tangent at contact."),
            (326, 654, "RHS congruence."),
        ]:
            write(x, y, t, 10)


data = json.loads((root / "data/questions.json").read_text(encoding="utf-8"))
for k in (1, 2):
    rows = {}
    for t in (
        (root / f"2026/Paper-{k}-layout.txt").read_text(encoding="utf-8").splitlines()
    ):
        pg, y, ident, sc, skill, body = t.split("|", 5)
        rows.setdefault(int(pg), []).append(
            (float(y), ident, sc, skill, body.split("~"))
        )
    save = root / f"2026/Paper-{k}-solution-layer.pdf"
    c = Canvas(str(save), pagesize=(595.276, 841.890), pageCompression=1, invariant=1)
    c.setTitle(
        f"2026 Higher Level Mathematics · Paper {k} · Worked solutions and marks"
    )
    c.setAuthor("Ronan Downes · teaching materials")
    md = [
        f"# 2026 Higher Level Mathematics · Paper {k}",
        "",
        "Worked solutions. Mark bands are listed from zero to full credit. Where several parts share a scale, apply it once.",
        "",
    ]
    for n in range(1, 33):
        H = 841.890
        if n in rows:
            q = int(re.match(r"\d+", rows[n][0][1])[0])
            meta = data[f"2026-{k}"][q - 1]
            if n == meta["exam"][0]:
                md.extend(
                    [
                        f"## Question {q}",
                        "",
                        f"**{meta['strand']}** · {meta['skill']}.",
                        "",
                    ]
                )
            write(84, 26, f"Q{q}  ·  {meta['strand']}", 8.5, "Bold", grey)
            draw_marks(k, n, rows[n])
            for j, l in enumerate(wrap(meta["skill"], 445, "Regular", 8.2)):
                write(84, 39 + j * 10, l, 8.2, "Regular", grey)
            for y, ident, sc, skill, lines in rows[n]:
                x = 96
                width = 424
                size = 11.15
                if (k, n) == (2, 5) and y < 300:
                    width = 167
                    size = 10
                if (k, n) == (1, 29) and y < 350:
                    width = 176
                    size = 9.3
                if (k, n) == (2, 8) and y < 500:
                    size = 9.2
                if (k, n) == (1, 27):
                    size = 9.8
                if (k, n) == (2, 24):
                    size = 10
                if any("$" in sent for sent in lines):
                    blank = (182, 680) if (k, ident) == (1, "1b") else None
                    worked_steps(99, y, skill, lines, blank)
                else:
                    if skill:
                        write(x, y, skill, 10.6, "Bold")
                        y += 18
                    for sent in lines:
                        for sub in wrap(sent, width, "Regular", size):
                            write(x, y, sub, size)
                            y += size * 1.38
                        y += 2
                md.append(f"**{ident}" + (" · " + skill if skill else "") + "**")
                md += ["", *["- " + v for v in lines], ""]
                if sc != "-":
                    md.extend(
                        [
                            "Marks "
                            + sc
                            + " · "
                            + ", ".join(map(str, scales[sc]))
                            + ".",
                            "",
                        ]
                    )
            extras(k, n)
        c.showPage()
    c.save()
    (root / f"2026/Paper-{k}-worked-solutions.md").write_text(
        "\n".join(md).rstrip() + "\n", encoding="utf-8"
    )
