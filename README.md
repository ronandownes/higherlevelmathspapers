# Leaving Certificate Mathematics · Higher Level

English-language Papers 1 and 2, **2014–2026**. Each of the 246 questions has a mathematical skill description, an original-paper page and the matching worked section in the State Examinations Commission marking scheme.

[Open the archive](https://ronandownes.github.io/past_papers_lc_maths_hl/) · [Topic booklets](https://ronandownes.github.io/past_papers_lc_maths_hl/?view=booklets) · [Syllabus section index](SECTIONS.md)

The worked papers retain the original pages, with blue solutions and green mark scales. For detailed partial credit, follow the SEC marking scheme. The two A4 booklet editions have matching page numbers and linked contents. Use **Find a question** to choose a section or year and **Make a booklet** to assemble a shorter selection in your browser.

**2026 teaching expositions** · [Paper 1](2026/Paper-1-worked-solutions.md) · [Paper 2](2026/Paper-2-worked-solutions.md)
**Find a method** · [Browse all questions by strand](SKILLS.md)

| Year | Original Paper 1 | Original Paper 2 | Expositions and skill guide |
|---|---|---|---|
| **2026** | [Paper 1](https://ronandownes.github.io/past_papers_lc_maths_hl/papers/2026-P1.pdf) | [Paper 2](https://ronandownes.github.io/past_papers_lc_maths_hl/papers/2026-P2.pdf) | [Questions and worked methods](guides/2026.md) |
| **2025** | [Paper 1](https://ronandownes.github.io/past_papers_lc_maths_hl/papers/2025-P1.pdf) | [Paper 2](https://ronandownes.github.io/past_papers_lc_maths_hl/papers/2025-P2.pdf) | [Questions and worked methods](guides/2025.md) |
| **2024** | [Paper 1](https://ronandownes.github.io/past_papers_lc_maths_hl/papers/2024-P1.pdf) | [Paper 2](https://ronandownes.github.io/past_papers_lc_maths_hl/papers/2024-P2.pdf) | [Questions and worked methods](guides/2024.md) |
| **2023** | [Paper 1](https://ronandownes.github.io/past_papers_lc_maths_hl/papers/2023-P1.pdf) | [Paper 2](https://ronandownes.github.io/past_papers_lc_maths_hl/papers/2023-P2.pdf) | [Questions and worked methods](guides/2023.md) |
| **2022** | [Paper 1](https://ronandownes.github.io/past_papers_lc_maths_hl/papers/2022-P1.pdf) | [Paper 2](https://ronandownes.github.io/past_papers_lc_maths_hl/papers/2022-P2.pdf) | [Questions and worked methods](guides/2022.md) |
| **2021** | [Paper 1](https://ronandownes.github.io/past_papers_lc_maths_hl/papers/2021-P1.pdf) | [Paper 2](https://ronandownes.github.io/past_papers_lc_maths_hl/papers/2021-P2.pdf) | [Questions and worked methods](guides/2021.md) |
| **2020** | [Paper 1](https://ronandownes.github.io/past_papers_lc_maths_hl/papers/2020-P1.pdf) | [Paper 2](https://ronandownes.github.io/past_papers_lc_maths_hl/papers/2020-P2.pdf) | [Questions and worked methods](guides/2020.md) |
| **2019** | [Paper 1](https://ronandownes.github.io/past_papers_lc_maths_hl/papers/2019-P1.pdf) | [Paper 2](https://ronandownes.github.io/past_papers_lc_maths_hl/papers/2019-P2.pdf) | [Questions and worked methods](guides/2019.md) |
| **2018** | [Paper 1](https://ronandownes.github.io/past_papers_lc_maths_hl/papers/2018-P1.pdf) | [Paper 2](https://ronandownes.github.io/past_papers_lc_maths_hl/papers/2018-P2.pdf) | [Questions and worked methods](guides/2018.md) |
| **2017** | [Paper 1](https://ronandownes.github.io/past_papers_lc_maths_hl/papers/2017-P1.pdf) | [Paper 2](https://ronandownes.github.io/past_papers_lc_maths_hl/papers/2017-P2.pdf) | [Questions and worked methods](guides/2017.md) |
| **2016** | [Paper 1](https://ronandownes.github.io/past_papers_lc_maths_hl/papers/2016-P1.pdf) | [Paper 2](https://ronandownes.github.io/past_papers_lc_maths_hl/papers/2016-P2.pdf) | [Questions and worked methods](guides/2016.md) |
| **2015** | [Paper 1](https://ronandownes.github.io/past_papers_lc_maths_hl/papers/2015-P1.pdf) | [Paper 2](https://ronandownes.github.io/past_papers_lc_maths_hl/papers/2015-P2.pdf) | [Questions and worked methods](guides/2015.md) |
| **2014** | [Paper 1](https://ronandownes.github.io/past_papers_lc_maths_hl/papers/2014-P1.pdf) | [Paper 2](https://ronandownes.github.io/past_papers_lc_maths_hl/papers/2014-P2.pdf) | [Questions and worked methods](guides/2014.md) |

## Rebuild the live collection

Edit [SECTIONS.md](SECTIONS.md) to change the section descriptions and individual question tags. Use a separate table row for each valid question in a section. Keep exam page positions, the original question descriptions and SEC page references in [data/questions.json](data/questions.json).

On Linux with Python 3.11 or newer and DejaVu Sans installed in the standard system font directory, run the following commands in this repository.

```sh
python3 -m pip install -r requirements-publish.txt
python3 tools/publish.py
```

The build verifies the exam editions in [data/sources.json](data/sources.json), renders the teaching solutions, checks question bookmarks, and generates the guides and four booklets. Copy the contents of `publish/` into `past_papers_lc_maths_hl/` in `ronandownes.github.io`, retaining the site's HTML, CSS, JS and vendor files. Keep the PDFs there as the sole published set. The site reads its own catalogue and PDF files. The original source URLs and checksums remain available for provenance.

## Reading the marking scales

Where the SEC summary and detailed notes differ, these papers use the detailed notes. Examples include 2014 Paper 2 Q9, 2015 Paper 1 Q7(b)(i) and 2020 Paper 2 Q4. Some calculations show both the effect of rounding an intermediate value and the result using full precision. In 2017 Paper 1 Q4(a) the first daily reading below the threshold is day 13, twelve days after the initial reading.

## Earlier side-by-side editions

Open PowerShell in this checkout and run the following command. Python 3.11 or later is required. The script creates an isolated Python environment here and fetches the verified editions on its first run.

```powershell
.\Build-Papers.ps1
```

Open `papers/2026/Paper-1-Original.pdf` to attempt the paper, then `papers/2026/Paper-1-Exposition.pdf` to check your method. Each year has the same four filenames. A single year can be built with `.\Build-Papers.ps1 -Year 2026`.

On Linux or macOS with Python 3.11 or later and the dependency in `requirements.txt` installed, run `python3 tools/build_papers.py`.

## Editing the 2026 grading and working

The numbered layout files in `2026/` record the original page, vertical position, part, marking scale, teaching cue and working. The green codes and scores share a centre line with 10 mm between scores on the standard grid. For diagrams and shorter spaces, `MARK_RANGES` in `tools/render_2026.py` sets the first and last baselines. Leave at least 8 mm between choices so a pen circle fits. The first two parts of Paper 1 use inline maths in the layout file for both the PDF and the teaching notes. To regenerate the printable layers and text editions, install the packages in `requirements-publish.txt` and run `python tools/render_2026.py --font-dir PATH_TO_DEJAVU_FONTS`. Then build that year again.

## How the earlier expositions read

- **2026.** Both 32-page facsimiles retain the paper’s pages and working spaces. Teaching solutions are in blue. The marks in green show the SEC scale from zero to full credit. A scale shared by several subparts is shown once. The graph transformations, pie chart, reflected triangle and fitted line are drawn on the printed diagrams.
- **2016–2025.** Each spread places the original question beside its full SEC model solution and marking guidance. Matched workings also appear in clear answer spaces where they fit legibly. A question with several pages of working continues on the following spread. PDF bookmarks navigate by question.
- **2014–2015.** The SEC provided solutions in a worked-paper format. The study edition pairs those filled question pages with the corresponding marking guidance.

The 2014 papers identify the final phase of Project Maths. The 2020 papers are from the postponed written sitting. Paper structure, marks and choice vary by year. Follow the directions printed on the paper you are using.

The examination papers and official schemes are credited to the State Examinations Commission. The public links open copies on GitHub Pages. The source manifest records the Maynooth archive and the archived schemes. The two 2026 teaching texts, printable solution layers and question guides are stored here. The builder keeps downloaded originals, schemes and composed PDFs inside this checkout and verifies the source files against their recorded SHA-256 digests.

[SEC examination material](https://www.examinations.ie/exammaterialarchive/) · [Maynooth examination-paper archive](https://archive.maths.nuim.ie/staff/dmalone/StateExamPapers/)
