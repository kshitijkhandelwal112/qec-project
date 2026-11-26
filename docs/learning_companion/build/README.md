# Build output: the Volume I, II and III PDFs

The Markdown files of the companion are the **source of truth**. The PDF is generated from them and is git-ignored
(`/docs/learning_companion/**/*.pdf` in the repository's `.gitignore`). If the PDF and the Markdown disagree, rebuild.

## What gets built

**QEC_Volume_I_Foundations.pdf** (in this folder after a build) has the following parts, in order:

- a cover page;
- a table of contents with page numbers;
- "How to use this volume", which states the conventions and the status of the text;
- Chapters 1–10;
- Appendix A, the solutions to all exercises, one section per chapter;
- Appendix B, the glossary;
- Appendix C, the bibliography with its verification status.

The page layout is A4, with running headers (chapter on the left, section on the right) and page numbers. PDF
bookmarks mirror the table of contents.

## Requirements (macOS)

| Tool | Version used | Install | Notes |
|---|---|---|---|
| Pandoc | 3.13 | `brew install pandoc` | Markdown → LaTeX |
| Tectonic | 0.17.0 | `brew install tectonic` (installed 2026-11-25 with the user's permission) | Self-contained XeTeX engine. The first build downloads the TeX packages and fonts it needs from the internet into its cache, which is slow (the first build here took several tens of minutes); later builds use the cache |
| Python | 3.x | system or project `.venv` | standard library only |
| Swift | Apple's (Xcode command-line tools) | already on macOS dev machines | only for the checks (`pdftool.swift` uses PDFKit) |

Fonts: TeX Gyre Pagella and TeX Gyre Pagella Math (from Tectonic's bundle), Menlo for code (macOS), Zapf Dingbats
for ✓ ✔ (macOS). Two symbols are mapped because the text font lacks them: the ⭑ "optional section" marker is printed
as a ⋆ star, and ⟺ as the maths symbol $\Longleftrightarrow$.

## How to build and check

From the repository root:

```bash
python3 docs/learning_companion/build/volume1/build_volume1.py            # writes the PDF here
python3 docs/learning_companion/build/volume1/check_volume1_pdf.py        # compares the PDF with the sources
```

Add `--keep-work` to the build to keep the combined Markdown, the LaTeX file and the TeX log in a `work` folder
next to the build script (useful when something looks wrong).

## Files in `volume1/`

| File | Role |
|---|---|
| [build_volume1.py](volume1/build_volume1.py) | Assembles the sources in order, applies presentation-only changes (listed in its docstring), runs pandoc and Tectonic |
| [preamble.tex](volume1/preamble.tex) | Page layout, headers, heading styles, table of contents, symbol mappings |
| [check_volume1_pdf.py](volume1/check_volume1_pdf.py) | Automatic checks of the PDF against the sources (listed in its docstring); writes `check_report.txt` |
| [pdftool.swift](volume1/pdftool.swift) | PDFKit helper: page text, outline, page images, text extents |
| `build_info.json`, `last_build.log`, `check_report.txt` | Written by the last build/check |

## Result of the first verified build (2026-11-25)

- 188 pages (A4): cover, contents, "How to use this volume" (front matter numbered i, ii, …), Chapters 1–10 (numbered
  from 1), Appendix A solutions, Appendix B glossary, Appendix C bibliography; 323 PDF bookmarks, in that order.
- `check_volume1_pdf.py`: **no HARD problems**. All 2,990 source items (headings, paragraphs, list items, table cells,
  code lines) found in the PDF text. Two needed help: one matched with a single word differing because text
  extraction fuses `\bar X` with the preceding word ("arē𝑋"); one paragraph was confirmed by eye on its page
  (`CONFIRMED_BY_EYE` in the checker). All 77 equation tags, all 130 exercise numbers in Appendix A, no raw LaTeX in the
  page text, no missing glyphs, no undefined references, no clipped text.
- Known cosmetic issues (SOFT): four pages where a long inline formula that LaTeX cannot break reaches 6–30 pt into
  the right margin (still well inside the paper): the depolarizing-convention paragraph in Chapter 7, Example 8.2's
  standard-error line, and solutions 7.6 and 10.9. Some table headers wrap awkwardly in narrow columns.
- Pages inspected visually: cover, contents, a page of Chapter 2 with displayed equations, Figure 2.1, Chapter 7 §D.3
  (bra-kets, boxed rule, table), a Chapter 8 page with code and an ASCII diagram, Appendix A, Appendix C.
- Conversion problems found and fixed in the build (sources untouched): `$\bar X = $` (space before the closing
  dollar, accepted by Obsidian but not by pandoc) made LaTeX stop; `\|` inside maths in table cells would have printed
  a double bar ‖ instead of |; long code-font paths ran into the margin; an over-wide boxed equation (7.1) was clipped;
  a bare "Chapter 7" in a reference to another book (Preskill) was being linked to this book's Chapter 7; a long URL
  overflowed its table column; pandoc's plain title page duplicated the cover.

## What the build changes, and what it does not

The build changes presentation only. Chapter titles lose the "Chapter N." prefix because LaTeX prints it.
Section labels (A–K, D.k) are kept exactly. Links between companion files become internal links, or the file path
when the file is not in the PDF. "Chapter N §D.k" references become clickable (a bare "Chapter N" is not linked,
because it may refer to another book). Code blocks are set in a smaller font when their longest line would not fit the
page; inline code may break after `_ / . ( [ ,`; an over-wide displayed equation is scaled down to the line width
(only if it is wider); `$… = $` is read as `$… =$`; `\|` in table maths is printed as a single bar. **No sentence, number, equation or claim is changed or dropped**;
`check_volume1_pdf.py` checks every paragraph, table row, code line, heading, equation tag and exercise number of
the sources against the PDF text.

---

# Volume II PDF (Chapters 11–19)

**QEC_Volume_II_Stabilizer_Surface_Decoding.pdf** (in this folder after a build; git-ignored like Volume I's) has the same parts and
design as Volume I: cover; contents with page numbers (front matter numbered i, ii, …); "How to use this volume"; Chapters 11–19
(numbered 11–19, pages from 1); Appendix A, solutions; Appendix B, the glossary (both volumes); Appendix C, the bibliography. PDF
bookmarks mirror the contents.

## How to build and check

```bash
python3 docs/learning_companion/build/volume2/build_volume2.py            # writes the PDF here (about 10 s once Tectonic's cache is warm)
python3 docs/learning_companion/build/volume2/check_volume2_pdf.py        # compares the PDF with the sources; writes volume2/check_report.txt
```

The Volume II scripts are a **copy-and-adapt** of the Volume I scripts (decision L36): `build_volume1.py`, `check_volume1_pdf.py`,
`preamble.tex` and `pdftool.swift` are not changed. The Volume II build reads `volume1/preamble.tex` at build time (only the PDF title metadata
is replaced) and imports the code-block sizing and helpers from `build_volume1.py`, so the two volumes look the same.

## What the Volume II build adds to Volume I's presentation rules

All presentation-only; no sentence, number, equation or claim of the sources is changed or dropped (checked by H3 below).

| Rule | Why |
|---|---|
| Chapter counter starts at 11 | Chapters are numbered through both volumes |
| "Chapter N §…/Example/Exercise" with N = 11–19 become links; with N = 1–10 they get the marker **(Vol. I)** | Volume I is a separate PDF; cross-PDF links are not used. A bare "Chapter N" is not changed (it may name another book's chapter); the front matter explains the numbering |
| A blank line before a list that is written directly under a line of text (only items starting "- ", "* ", "1. " after a paragraph line) | Pandoc otherwise merges such lists into the paragraph ("Main concepts. - … - …"); 59 lists in Volume II. Sentences that merely wrap onto a line starting "(b)" or "+ 8,685,305" stay text |
| Pipe-table column widths follow the contents (each column at least as wide as its longest unbreakable word; the rest shared by content); \small or \footnotesize only if the minimum widths do not fit | The sources' equal `---` separators gave equal columns, which made the E5.1 table's columns overlap |
| "Ragged" break points in inline code (stretch only at the end of a line); no hyphenation in inline code; a break allowed after "arXiv:" | A paragraph starting with a long code call ran 24 pt into the margin; a first attempt with plain stretch opened gaps inside identifiers and was replaced |
| pandoc's early `\mainmatter` removed | Otherwise "How to use this volume" is numbered 1, like Chapter 11 |

## Checks (`check_volume2_pdf.py`)

HARD (H1–H8 as Volume I, adapted, plus new ones): outline order of Chapters 11–19, solutions, glossary, bibliography (H1); every heading,
paragraph, list item, table cell and code line found in the page text (H2/H3); equation tags (H4); exercise numbers in Appendix A **and
exercise count = solution count per chapter** (H5); no raw LaTeX, except tokens that occur verbatim in a source code block (H6); nothing clipped
(H7); no missing glyph, undefined or multiply defined reference (H8); **printed chapter numbers 11–19** (H9); **no dangling link** (H10);
**every in-volume cross-reference is a link** (H11); **every Volume I reference carries "(Vol. I)"** (H12); **contents page numbers** (H13).
SOFT: overfull boxes with a source snippet (S1), near-empty pages (S2), one-word differences (S3), margin overhang (S4), items confirmed by eye
(S5), words found only with spaces removed, e.g. a URL broken across lines (S6), wrapped table cells found word by word (S7). The text comparison
strips combining marks (PDF text extraction fuses the bar of $\bar X$ with the preceding word) and pairs inline-code spans left to right.

## Result of the first verified build (2026-11-26)

- 186 pages (A4); 282 bookmarks; Chapters 11–19 on PDF pages 10–149; Appendix A from page 150.
- `check_volume2_pdf.py`: **no HARD problems**. 2,738 source items found; 51 equation tags; exercises/solutions 14/14, 14/14, 13/13, 12/12,
  12/12, 13/13, 12/12, 12/12, 12/12; 85 in-volume reference links; 92 "(Vol. I)" markers for 92 Volume I references; 0 dangling links; 0 missing
  glyphs; **1 overfull box (4.6 pt)**, down from 38 in the first build and 482 in the earlier smoke test without this pipeline.
- SOFT notes (9), all looked at on the page: 2 one-word differences (✓ and ≡ in Chapter 19's summary block), 1 URL broken across lines (Preskill,
  bibliography), 4 wrapped table cells in Chapter 13's E5.1 table (page 51), 1 list item that starts with code and reaches 4.6 pt into the
  margin (page 139).
- Pages inspected visually (rendered with `pdftool.swift`, looked at by the authoring AI; printed page numbers):
  - *on the final build* (12 pages): contents i; "How to use this volume" vii; Chapter 11 p. 4 ("(i)/(ii)/(iii)" list); Chapter 13 p. 42 (E5.1 table);
    Chapter 15 pp. 71 (lists, inline code, equations) and 73 (circuit code block); Chapter 18 p. 118 (decoding-graph diagram, lists); Chapter 19
    pp. 130 (lists starting with code) and 135 (visual summary, ✓/≡); Appendix A p. 141; glossary p. 157; bibliography p. 175;
  - *on an earlier build of the same session* (6 pages; changes made afterwards affect only inline-code line breaks and front-matter page numbers): cover; the
    first page of Chapter 11 and pp. 3, 5 (equations (11.1)–(11.5)); Chapter 16 p. 84 (layout diagram); Chapter 17 p. 104 (E7.1 table).
- Known cosmetic issues: 9 of 38 code blocks are set at 6 pt or smaller because their longest line is long (the same sizing rule as Volume I; the
  ASCII summaries "F. Visual summary" and the decoding-graph diagram are the main cases); legible, but small in print.

## Found in Volume I's PDF while building Volume II (fixed in session 15, see "Rebuild of all three PDFs" at the end)

1. **Lists written directly under a line of text are merged into the paragraph** (12 places in Volume I's sources, e.g. "Main concepts." and
   "Readiness checklist." blocks). The Volume II rule above would fix it.
2. **"How to use this volume" is numbered 1**, the same number as Chapter 1's first page (pandoc's template starts `\mainmatter` after the
   contents). The statement under "Result of the first verified build" above that the front matter is numbered i, ii, … holds for the cover and the
   contents only.

---

# Volume III PDF (Chapters 20–27)

**QEC_Volume_III_Noise_Thresholds_Experiments.pdf** (in this folder after a build; git-ignored like the others) has the same parts and design as Volumes I–II:
- a cover;
- contents with page numbers (front matter numbered i, ii, …);
- "How to use this volume", which also states what the volume does **not** claim (no threshold estimate, no novelty, no hardware result; Chapter 27's designs are plans);
- Chapters 20–27 (numbered 20–27, pages from 1);
- Appendix A, solutions; Appendix B, the glossary (all three volumes); Appendix C, the bibliography.

PDF bookmarks mirror the contents.

## How to build and check

```bash
python3 docs/learning_companion/build/volume3/build_volume3.py            # writes the PDF here (about 7 s once Tectonic's cache is warm)
python3 docs/learning_companion/build/volume3/check_volume3_pdf.py        # compares the PDF with the sources; writes volume3/check_report.txt
```

The Volume III scripts are a **copy-and-adapt** of the Volume II scripts (decision L36). None of the Volume I or Volume II files is changed. Like Volume II's, the build reads
`volume1/preamble.tex` at build time (replacing only the PDF metadata, and adding the superscript mapping below) and imports the code-block sizing and helpers from `build_volume1.py`.

## What the Volume III build adds to Volume II's presentation rules

All presentation-only; no sentence, number, equation or claim of the sources is changed or dropped (checked by H3).

| Rule | Why |
|---|---|
| Chapter counter starts at 20; references with N = 20–27 become links | Chapters are numbered through all three volumes |
| References into Volume II (N = 11–19) get the marker **(Vol. II)**, as Volume I references get **(Vol. I)**; links to Volume II chapter files print as "label (Volume II, Chapter N)" | Three separate PDFs; no cross-PDF links |
| A section range "§D.2–D.3" takes one marker after the range; a marker already written in the source is not repeated; a marker that the source wrapped onto the next line is joined to the reference's line first | Volume III's sources write "(Vol. I)" themselves 26 times. The first build printed "(Vol. I) (Vol. I)" in 20 places and "§D.2 (Vol. I)–D.3 (Vol. I)" in one |
| Superscript digits ⁰ ⁴–⁹ are mapped to `\textsuperscript` | TeX Gyre Pagella has ¹ ² ³ but not the others; Example 24.3's "1.06×10⁸" was a missing glyph in the first build |
| The title page uses `\par\vspace` instead of `\\[2mm]` for its two-line subtitle | The post-processor reads `\[...\]` as display maths; the first build stopped with "Missing $ inserted" |

## Checks (`check_volume3_pdf.py`)

The same HARD checks H1–H13 and SOFT checks S1–S7 as Volume II, with Volume III's numbers. H12 is extended:
- it counts **(Vol. I)** and **(Vol. II)** markers separately against the references in the sources;
- it fails on any doubled marker or any marker inside a section range (added after the first build).

## Result of the first verified build (2026-11-26, companion session 13)

- **143 pages** (A4); 253 bookmarks; Chapters 20–27 on PDF pages 10–104 (printed 1–95); Appendix A from PDF page 105, glossary from 117, bibliography from 135.
- `check_volume3_pdf.py`: **no HARD problems**.
  - Source coverage: 2,367 source items found; 19 equation tags; exercises/solutions 12/12, 12/12, 12/12, 11/11, 11/11, 11/11, 10/10, 10/10.
  - Links and markers: 403 link annotations, 0 dangling; 72 in-volume reference links for 72 references; 28 "(Vol. I)" markers for 28 Volume I references and 32 "(Vol. II)" for 32 Volume II references; 0 doubled.
  - Typesetting: **0 missing glyphs; 1 overfull box (4.9 pt)**; nothing clipped; contents page numbers match.
- **SOFT notes (5), all looked at:**
  - 2 code lines confirmed by eye (S5): the label column of the ASCII summaries of Chapters 25 and 26 is extracted out of order by PDFKit; both lines are complete on PDF pages 77 and 88;
  - 1 one-word extraction difference and 1 URL broken across lines, both in the bibliography;
  - 1 overfull table header (the χ²/dof column of Chapter 23's headline-rule table, PDF page 49): no visible overlap.
- **Pages inspected visually** (rendered with `pdftool.swift`, looked at by the authoring AI; PDF page numbers, final build or one with only the marker fix after it):
  - front matter and chapter pages: 1 (cover), 2 (contents), 8 ("How to use this volume"), 14 ((20.2)–(20.3), "(Vol. II)" markers, the ⋆ marker), 17 (Chapter 20's worked examples and ASCII summary), 28 (E3.2 table and the underbraced (21.5)), 49 (Chapter 23's headline table with the overfull header), 62 (paired-count table, (24.3)–(24.4)), 72 (Chapter 25's git-evidence and H0–H5 tables), 77 and 88 (ASCII summaries of Chapters 25–26), 98 (Chapter 27's design and outcome tables);
  - appendices: 105 (Appendix A), 117 (glossary), 135 (bibliography).
- **Remaining cosmetic issues:**
  - 6 of 17 code blocks are set at 5.5–6 pt because their longest line is long: all six are "F. Visual summary" ASCII blocks, legible but small in print (as in Volume II);
  - the first bibliography page ends with a large gap because the next table row (a long entry) does not fit and moves to the next page;
  - inline code broken at ", " shows a slightly wider space ("only_first,  only_second") from the ragged-break rule;
  - a few nested parentheses where a source reference already sits in parentheses ("(Chapter 15 §D.6 (Vol. II))").

---

# Rebuild of all three PDFs (2026-11-26, integration session 15)

**Why.** The student approved fixing the two Volume I defects above (open item D10) and rebuilding all three PDFs, whose
glossary and bibliography appendices were older than their sources (D11). Sources changed since the previous builds, all
presentation or navigation text: the glossary (one duplicate entry merged; Volume II and III terms already added in
earlier sessions), the bibliography (Volume III entries), Chapter 1 (one clause on $p_L$/$P_L$), Chapter 2 (a numbering
note in §D.7), Chapter 14 (a prerequisite note under §D.5 and one clause in its header), solution 5.2 (numbering-neutral
wording). No number, equation or claim changed.

**Volume I build change** (`volume1/build_volume1.py`, transformation 8 in its docstring; ported from the Volume II
build): a blank line before a list written directly under a paragraph line, and removal of pandoc's early
`\mainmatter` before "How to use this volume". Before building, the old and new `transform` were run on every Volume I
source: the new one inserts **41** blank lines (the earlier "12 places" was an undercount) and leaves every non-blank line
identical. All 41 were looked at: each is a real list (summaries, readiness checklists, enumerations) that Obsidian and
GitHub already show as a list. The Volume II and III builds import only `code_size`, `git_info` and `run` from the Volume
I script, which were not changed.

| | Volume I | Volume II | Volume III |
|---|---|---|---|
| Pages (before → after) | 188 → **204** (the glossary appendix has grown with the terms of Volumes II–III; lists now take their own lines) | 186 → **192** | 143 → **143** |
| Checker | **No HARD problems**; 3,095 source items found | **No HARD problems**; 2,785 source items; links 85/85; "(Vol. I)" 92/92 | **No HARD problems**; 2,366 source items; links 72/72; markers 28/28 and 32/32, 0 doubled |
| SOFT notes | 13, the same kinds as the first build (four long inline formulas into the margin, overfull boxes, one eye-confirmed and one one-word extraction difference) | 10: the 9 of session 7 plus one one-word extraction difference in the bibliography (a DOI wrapped across lines; entry complete on the page) | 5, the same as session 13 |
| Front matter | "How to use this volume" now on page **viii** (was 1); Chapter 1 starts at page 1 | unchanged (roman) | unchanged (roman) |

**Pages looked at** (rendered with `pdftool.swift`, looked at by the authoring AI): Volume I PDF pages 9 (front matter,
page viii), 22 (Chapter 1's summary lists and checklist, now real lists), 29 (Chapter 2 §D.7 with the numbering note);
Volume II PDF pages 65 (Chapter 14 §D.5 with the prerequisite note) and 189 (the bibliography entry behind the new SOFT
note).

**Second rebuild, same day (session 15, after the trace was added).** Sources changed: Chapter 8 §D.1 (trace paragraph and
worked mini-example), Chapter 11 §B (one table cell), glossary (entry "Trace"). All three PDFs rebuilt; every checker **no
HARD problems**: Volume I 206 pages, 3,099 source items, 13 SOFT notes (same kinds); Volume II 192 pages, 2,786 items, links
85/85, "(Vol. I)" 92/92, 10 SOFT; Volume III 143 pages, 2,367 items, links 72/72, markers 28/28 and 32/32, 5 SOFT. Page looked
at: Volume I PDF page 108 (the trace paragraph and both matrices of the mini-example typeset correctly).
