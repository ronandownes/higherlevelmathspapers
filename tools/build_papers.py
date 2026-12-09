"""Build the English-language main-sitting collection inside this checkout."""

import argparse
import hashlib
import json
import os
import shutil
import tempfile
import urllib.request
from pathlib import Path

import fitz

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / ".source"
OUTPUT = ROOT / "papers"
SOURCES = json.loads((ROOT / "data/sources.json").read_text(encoding="utf-8"))
QUESTIONS = json.loads((ROOT / "data/questions.json").read_text(encoding="utf-8"))
PLACEMENTS = json.loads((ROOT / "data/placements.json").read_text(encoding="utf-8"))
GREEN = (0.0, 0.38, 0.15)
BLUE = (0.04, 0.21, 0.38)
GREY = (0.27, 0.32, 0.36)


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def source(name):
    meta = SOURCES[name]
    CACHE.mkdir(exist_ok=True)
    target = CACHE / (name + ".pdf")
    if target.exists():
        if digest(target) != meta["sha256"]:
            raise ValueError(
                f"{target} differs from the verified source. Existing file preserved."
            )
        return target
    request = urllib.request.Request(
        meta["url"], headers={"User-Agent": "Higher-Level-Maths-Study/1.0"}
    )
    with tempfile.NamedTemporaryFile(dir=CACHE, delete=False) as handle:
        temp = Path(handle.name)
    try:
        with (
            urllib.request.urlopen(request, timeout=60) as response,
            temp.open("wb") as handle,
        ):
            shutil.copyfileobj(response, handle)
        if digest(temp) != meta["sha256"]:
            raise ValueError(
                f"Different source edition received for {name}. Existing files preserved."
            )
        os.replace(temp, target)
    finally:
        temp.unlink(missing_ok=True)
    return target


def segments(doc, question, key):
    start, end = question[key], question[key + "_end"]
    parts = []
    for page in range(start[0], min(end[0], len(doc)) + 1):
        p = doc[page - 1]
        top = max(30, start[1] - 5) if page == start[0] else 34
        bottom = end[1] - 4 if page == end[0] else min(784, p.rect.height - 44)
        if bottom - top < 35:
            continue
        rect = fitz.Rect(43, top, min(p.rect.width - 39, 555), bottom)
        # Exclude a running header or white strip above the next question.
        words = [w for w in p.get_text("words", clip=rect) if w[4].strip()]
        if not words and not any(rect.intersects(d["rect"]) for d in p.get_drawings()):
            continue
        if page == end[0] and bottom < 117 and len(words) < 5:
            continue
        parts.append((page, rect))
    if not parts:
        raise ValueError(f"Missing {key} for question {question['number']}")
    return parts


def label(page, x, y, string, size=11, bold=False, colour=GREY):
    page.insert_text(
        (x, y), string, fontsize=size, fontname="hebo" if bold else "helv", color=colour
    )


def show_clipped(output, document, item, x, y, max_width, max_height):
    number, rect = item
    scale = min(max_width / rect.width, max_height / rect.height)
    target = fitz.Rect(x, y, x + scale * rect.width, y + scale * rect.height)
    output.show_pdf_page(target, document, number - 1, clip=rect)
    return target, scale


def green_scales(output, original, item, target, factor):
    import re

    number, clip = item
    model = original[number - 1]
    # The full official rubric remains visible beside each extract.
    last = -50
    for word in sorted(model.get_text("words", clip=clip), key=lambda w: w[1]):
        if word[4].lower() != "scale":
            continue
        rect = fitz.Rect(
            word[0] - 1,
            word[1] - 2,
            min(model.rect.width - 20, word[0] + 255),
            word[3] + 3,
        )
        text = " ".join(model.get_textbox(rect).split())
        match = re.search(
            r"Scale\s*(\d+[A-F])\s*\(\s*([\d,\s]+)\)", text, re.IGNORECASE
        )
        if not match:
            continue
        values = [int(x) for x in re.findall(r"\d+", match[2])]
        if (
            not values
            or values[0]
            or values[-1] != int(match[1][:-1])
            or values != sorted(set(values))
        ):
            continue
        y = max(target.y0 + (word[1] - clip.y0) * factor + 10, last + 30)
        if y > output.rect.height - 30:
            continue
        label(output, 1138, y, match[1], 9, True, GREEN)
        label(output, 1138, y + 12, ",".join(map(str, values)), 8.3, False, GREEN)
        last = y


def archive(year, number, original, scheme):
    key = f"{year}-{number}"
    early = year < 2016
    doc = fitz.open()
    toc = []
    for q in QUESTIONS[key]:
        if early:
            left_doc, right_doc = scheme, scheme
            lefts = segments(scheme, q, "model")
            rights = segments(scheme, q, "marks")
        else:
            left_doc, right_doc = original, scheme
            lefts = segments(original, q, "exam")
            rights = segments(scheme, q, "model")
        count = max(len(lefts), len(rights))
        toc.append([1, f"Question {q['number']} - {q['skill']}", len(doc) + 1])
        for i in range(count):
            lp = lefts[i * len(lefts) // count]
            rp = rights[i * len(rights) // count]
            page = doc.new_page(width=1191, height=847)
            label(
                page,
                26,
                28,
                f"{year}   /   Paper {number}   /   Question {q['number']}",
                16,
                True,
                BLUE,
            )
            label(
                page,
                26,
                50,
                q["skill"].replace("’", "'").replace("–", "-").replace("π", "pi"),
                11,
                False,
                BLUE,
            )
            label(
                page,
                26,
                73,
                f"{q['strand']}  |  "
                + (
                    f"SEC worked paper, p. {lp[0]}"
                    if early
                    else f"Examination, p. {lp[0]}"
                ),
                10,
            )
            label(
                page,
                598,
                73,
                (
                    "Marking guidance"
                    if early
                    else "Worked solution and marking guidance"
                )
                + f"  |  SEC marking scheme, p. {rp[0]}",
                11,
                True,
                GREEN,
            )
            page.draw_line((584, 62), (584, 823), color=(0.76, 0.81, 0.82), width=0.7)
            dest, scale = show_clipped(page, left_doc, lp, 26, 84, 540, 730)
            if not early:
                for box in PLACEMENTS[key]:
                    if box["question"] != q["number"] or box["exam_page"] != lp[0]:
                        continue
                    rect = fitz.Rect(box["rect"])
                    if not lp[1].contains(rect):
                        continue
                    pos = fitz.Rect(
                        dest.x0 + (rect.x0 - lp[1].x0) * scale,
                        dest.y0 + (rect.y0 - lp[1].y0) * scale,
                        dest.x0 + (rect.x1 - lp[1].x0) * scale,
                        dest.y0 + (rect.y1 - lp[1].y0) * scale,
                    )
                    page.show_pdf_page(
                        pos, scheme, box["model_page"] - 1, clip=fitz.Rect(box["clip"])
                    )
            ref, scale = show_clipped(page, right_doc, rp, 598, 84, 530, 730)
            green_scales(page, right_doc, rp, ref, scale)
            label(
                page,
                26,
                831,
                f"Leaving Certificate Mathematics  |  Higher Level  |  Q{q['number']}  |  {i + 1}/{count}",
                9,
            )
    doc.set_toc(toc)
    return doc


def current(number, original):
    layer = ROOT / "2026" / f"Paper-{number}-solution-layer.pdf"
    with fitz.open(layer) as overlay:
        if len(overlay) != len(original):
            raise ValueError("The solution layer belongs to a different edition.")
        for i, page in enumerate(original):
            p = overlay[i]
            if p.get_text().strip() or p.get_drawings():
                page.show_pdf_page(page.rect, overlay, i)
    original.set_toc(
        [
            [1, f"Q{q['number']} - {q['skill']}", q["exam"][0]]
            for q in QUESTIONS[f"2026-{number}"]
        ]
    )
    return original


def build(year, number):
    original_name = f"{year}-P{number}"
    source_path = source(original_name)
    folder = OUTPUT / str(year)
    folder.mkdir(parents=True, exist_ok=True)
    exam = folder / f"Paper-{number}-Original.pdf"
    if exam.exists() and digest(exam) != SOURCES[original_name]["sha256"]:
        raise ValueError(f"Different original at {exam}. Existing file preserved.")
    if not exam.exists():
        try:
            os.link(source_path, exam)
        except OSError:
            shutil.copyfile(source_path, exam)
    result = folder / f"Paper-{number}-Exposition.pdf"
    recorded = folder / f".Paper-{number}-build.sha256"
    if result.exists() and (
        not recorded.exists() or recorded.read_text().strip() != digest(result)
    ):
        raise ValueError(
            f"Locally edited exposition at {result}. Existing file preserved."
        )
    with fitz.open(exam) as original:
        if year == 2026:
            doc = current(number, original)
        else:
            with fitz.open(source(f"{year}-scheme")) as scheme:
                doc = archive(year, number, original, scheme)
        doc.set_metadata(
            {
                "title": f"Leaving Certificate Higher Level Mathematics {year}, Paper {number} - Exposition",
                "subject": "Worked mathematics and marks",
                "author": "Study edition; examination materials: State Examinations Commission",
            }
        )
        with tempfile.NamedTemporaryFile(
            dir=folder, suffix=".pdf", delete=False
        ) as stream:
            temp = Path(stream.name)
        try:
            doc.save(temp, garbage=4, deflate=True)
            with fitz.open(temp) as checked:
                if len(checked.get_toc()) != len(QUESTIONS[f"{year}-{number}"]):
                    raise ValueError("Incomplete question index.")
            os.replace(temp, result)
            recorded.write_text(digest(result))
        finally:
            temp.unlink(missing_ok=True)
            if doc is not original:
                doc.close()
    print(
        f"{year} Paper {number}: original + exposition  |  {result.relative_to(ROOT)}"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--year", type=int, choices=range(2014, 2027))
    parser.add_argument("--paper", type=int, choices=[1, 2])
    args = parser.parse_args()
    for year in [args.year] if args.year else range(2026, 2013, -1):
        for paper in [args.paper] if args.paper else [1, 2]:
            build(year, paper)
