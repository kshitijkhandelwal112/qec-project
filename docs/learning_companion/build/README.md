# Build output: the Volume I PDF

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
