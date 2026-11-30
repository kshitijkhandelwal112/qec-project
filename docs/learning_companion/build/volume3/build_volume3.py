"""Build the Volume III PDF (Chapters 20-27) from the companion's Markdown sources.

Copy-and-adapt of build/volume2/build_volume2.py (decision L36), which is itself a copy-and-adapt of the Volume I build.
Neither earlier build is changed; their design is reused. The page layout, fonts, headings, symbol mappings and hyperlink style come from volume1/preamble.tex (read at
build time, only the PDF title metadata is replaced); the code-block sizing, git information and command runner are
imported from build_volume1.py. The Markdown files are the source of truth and are never modified.

Run from the repository root:

    python3 docs/learning_companion/build/volume3/build_volume3.py             # build the PDF
    python3 docs/learning_companion/build/volume3/build_volume3.py --keep-work # also keep the .md/.tex/.log

Requires: pandoc (3.x) and tectonic on PATH. Python standard library only.
Output: docs/learning_companion/build/QEC_Volume_III_Noise_Thresholds_Experiments.pdf (tracked in git; see build/README.md), plus build_info.json.

Transformations (presentation only; no sentence, number, equation or claim is changed or dropped):
  Volume III differences from the Volume II build: chapter counter starts at 20; references into Volume II (N = 11-19)
  get the marker "(Vol. II)" exactly as references into Volume I get "(Vol. I)"; links to Volume II chapter files print as
  "label (Volume II, Chapter N)"; front matter and title page describe Volume III. All other rules are Volume II's:
  1-4, 6. As in Volume I: chapter titles lose "Chapter N." (LaTeX prints the number; the counter starts at 11); section
     labels A-K, D.k, Example N.m are kept and not re-numbered; solution files become sections of Appendix A; links
     between companion files become internal links or the file path; code blocks get a font size that fits the page;
     "$... = $" is read as "$... =$"; "\\|" inside table maths prints as a single bar.
  5'. Cross-references. "Chapter N §D.k" and "Chapter N, Example N.m" for N = 20-27 become internal links ("Chapter 22
     §22.4" style is read as §D.4). The same references with N = 1-10 point into Volume I and with N = 11-19 into Volume II,
     which are separate PDFs: the build appends the marker "(Vol. I)" or "(Vol. II)" after them (not a link). A bare "Chapter N" is never changed, as in Volume I,
     because it may name another book's chapter; the front matter explains that chapters 1-10 are in Volume I.
  7. Links to Volume I chapter files are printed as "label (Volume I, Chapter N)".
  8. Lists written directly under a line of text (no blank line; Obsidian shows them as lists, pandoc would merge them
     into the paragraph) get a blank line before their first item. Only items starting with "- ", "* " or "1. " that
     follow a paragraph line are affected, so wrapped sentences such as "(b) ..." or "+ 8,685,305" stay text.
  9. Pipe tables: the separator row is rewritten so that pandoc's column widths follow the contents (the sources use
     equal "---" separators, which gave every column the same width and made wide numeric tables overlap); tables with
     8 or more columns are set one size smaller (\\small). Cell contents are unchanged.
  10. LaTeX level (Volume I rules, plus): break points inside inline code are "ragged" (stretch only at a line end),
      inline code is never hyphenated, a line may break after "arXiv:", and the front matter keeps roman page numbers
      (pandoc's early \\mainmatter is removed).
"""

import argparse
import datetime
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
BUILD = HERE.parent
COMP = BUILD.parent                       # docs/learning_companion
REPO = COMP.parents[1]
VOL = COMP / "03_volume_experiments"
VOL1 = COMP / "01_volume_foundations"
VOL2 = COMP / "02_volume_advanced_qec"
OUT_PDF = BUILD / "QEC_Volume_III_Noise_Thresholds_Experiments.pdf"
sys.path.insert(0, str(BUILD / "volume1"))
import build_volume1 as V1  # noqa: E402  (reused: code_size, run, git_info)

FIRST = 20
CHAPTERS = [
    ("ch20_noise_models.md", "Noise models revisited"),
    ("ch21_monte_carlo_statistics.md", "Monte Carlo statistics"),
    ("ch22_thresholds.md", "Thresholds"),
    ("ch23_phase9_critical.md", "Phase 9, read critically"),
    ("ch24_correlated_matching_paired.md", "Correlated matching and paired comparisons"),
    ("ch25_phase10_critical.md", "Phase 10, read critically"),
    ("ch26_reproducibility_evidence.md", "Reproducibility and evidence"),
    ("ch27_designing_followups.md", "Designing follow-up investigations"),
]
NUMBERS = list(range(FIRST, FIRST + len(CHAPTERS)))
GLOSSARY = COMP / "05_reference_material" / "glossary.md"
BIBLIO = COMP / "05_reference_material" / "bibliography.md"
VOL1_CHAPTERS = sorted(p.name for p in VOL1.glob("ch[0-9][0-9]_*.md"))
VOL2_CHAPTERS = sorted(p.name for p in VOL2.glob("ch[0-9][0-9]_*.md"))


# ------------------------------------------------------------------------------------------- link handling
def anchor_for(target, current_dir):
    if target.startswith("#"):
        return None
    path = (current_dir / target.split("#")[0]).resolve()
    for n, (name, _) in zip(NUMBERS, CHAPTERS):
        if path == (VOL / name).resolve():
            return f"#ch{n:02d}"
        if path == (VOL / "solutions" / f"ch{n:02d}_solutions.md").resolve():
            return f"#sol-ch{n:02d}"
    if path == GLOSSARY.resolve():
        return "#glossary"
    if path == BIBLIO.resolve():
        return "#bibliography"
    return None


def earlier_volume_chapter(target, current_dir):
    """(volume name, chapter number) if the link points to a chapter file of Volume I or II, else None."""
    path = (current_dir / target.split("#")[0]).resolve()
    for vol, folder, names in (("I", VOL1, VOL1_CHAPTERS), ("II", VOL2, VOL2_CHAPTERS)):
        for name in names:
            if path == (folder / name).resolve():
                return vol, int(name[2:4])
    return None


LINK = re.compile(r"(?<!!)\[([^\]]+)\]\(([^)\s]+)\)")


def rewrite_links(text, current_dir):
    def repl(m):
        label, target = m.group(1), m.group(2)
        if re.match(r"^[a-z]+://", target) or target.startswith("mailto:"):
            return m.group(0)
        anchor = anchor_for(target, current_dir)
        if anchor:
            return f"[{label}]({anchor})"
        earlier = earlier_volume_chapter(target, current_dir)
        if earlier:
            return f"{label} (Volume {earlier[0]}, Chapter {earlier[1]})"
        rel = (current_dir / target).resolve()
        try:
            shown = str(rel.relative_to(REPO))
        except ValueError:
            shown = target
        if label.strip("`") == target or label.strip("`").endswith(Path(target).name):
            return f"`{shown}` (not included in this PDF)"
        return f"{label} (`{shown}`, not included in this PDF)"
    return LINK.sub(repl, text)


def headings_index():
    """chapter number -> (set of D.k labels, set of example numbers 'N.m'), for cross-reference links."""
    idx = {}
    for n, (name, _) in zip(NUMBERS, CHAPTERS):
        text = (VOL / name).read_text()
        idx[n] = (set(re.findall(r"^### (D\.\d+)\b", text, re.M)), set(re.findall(r"^### Example (\d+\.\d+)\b", text, re.M)))
    return idx


# Volume III addition: two optional trailing groups (numbering of groups 1-8 unchanged, so the checker's use stays valid):
# a section range "–D.k" (so that "Chapter 7 §D.2–D.3" gets one marker after the range, not "§D.2 (Vol. I)–D.3"), and a
# marker already written in the source ("Chapter 7 §D.6 (Vol. I)"): Volume III's sources write it 26 times, and the first build
# printed "(Vol. I) (Vol. I)" in 20 places.
XREF = re.compile(r"Chapter (\d{1,2})(?:(,? §(D\.\d+)| §(\d+)\.(\d+))|(,? (Example|Exercise|Figure|Theorem) (\d+\.\d+)))?"
                  r"(?P<range>(?<=\d)[–-]D\.\d+)?(?P<mark> \(Vol\. I{1,2}\))?")


def link_xrefs(segment, idx):
    def repl(m):
        n = int(m.group(1))
        whole = m.group(0)
        if 1 <= n <= 19:
            # Volumes I and II: mark specific references only (a bare "Chapter N" may be another book's chapter), once.
            mark = " (Vol. I)" if n <= 10 else " (Vol. II)"
            if m.group("mark") or not (m.group(2) or m.group(6)):
                return whole
            return whole + mark
        if n not in idx:
            return whole
        d = m.group(3)
        if m.group(4):                         # syllabus style "Chapter 16 §16.6" -> D.6
            if int(m.group(4)) == n:
                d = f"D.{m.group(5)}"
            else:
                return whole
        if d and d in idx[n][0]:
            return f"[{whole}](#ch{n:02d}-{d.replace('.', '')})"
        if m.group(7) == "Example" and m.group(8) in idx[n][1]:
            return f"[{whole}](#ch{n:02d}-ex{m.group(8).split('.')[1]})"
        return whole
    return XREF.sub(repl, segment)


def protect_and_link(line, idx):
    """Apply link_xrefs only outside inline code, maths and existing links."""
    parts = re.split(r"(`[^`]*`|\$\$?[^$]*\$\$?|\[[^\]]*\]\([^)]*\))", line)
    return "".join(p if i % 2 else link_xrefs(p, idx) for i, p in enumerate(parts))


# ------------------------------------------------------------------------------------------- tables and lists
CELL_SPLIT = re.compile(r"(?<!\\)\|")


def split_cells(line):
    """Cells of a pipe-table row; '|' inside $...$ or `...` is not a separator."""
    protected = re.sub(r"\$[^$]*\$|`[^`]*`", lambda m: m.group(0).replace("|", "\0"), line.strip())
    cells = CELL_SPLIT.split(protected.strip("|"))
    return [c.replace("\0", "|").strip() for c in cells]


def _text_of(cell):
    """Roughly what a cell prints: LaTeX commands count as one character, markup is dropped."""
    t = re.sub(r"\\(?:mathbf|mathcal|operatorname|text|lvert|rvert|vert|bar|frac|tfrac|dfrac|left|right)\b", "", cell)
    t = re.sub(r"\\[A-Za-z]+", "x", t)
    return re.sub(r"[{}$*^]|\]\([^)]*\)|\[(?=[^\]]*\]\()", "", t).strip()


def _units(word):
    """Approximate printed width of a word in units of an average lower-case letter (capitals and digits are wider)."""
    return sum(1.35 if ch.isupper() else (1.05 if ch.isdigit() else 1.0) for ch in word)


def _unbreakable_words(cell):
    words = []
    for w in _text_of(cell).split():
        if "`" in w or "_" in w or "/" in w:              # inline code may break after _ / . ( ,  (transformation 10)
            words += [x for x in re.split(r"(?<=[_/.(,])", w.replace("`", "")) if x]
        else:
            words.append(w.replace("`", ""))
    return words


def retable(rows):
    """Rewrite a pipe table's separator so that column widths follow the contents (transformation 9).

    Each column gets at least the width of its longest unbreakable word (plus one unit); the rest of the line is shared in
    proportion to how much more each column's longest cell would like. If even the minimum widths do not fit at normal
    size, the table is set in \\small or \\footnotesize. Pandoc turns the dash counts into relative column widths."""
    if len(rows) < 2 or not re.match(r"^\s*\|[-:| ]+\|\s*$", rows[1]):
        return rows
    header, sep, body = rows[0], rows[1], rows[2:]
    seps = split_cells(sep)
    cells = [split_cells(r) for r in [header] + body]
    ncol = len(seps)
    minw, want = [], []
    for j in range(ncol):
        col = [r[j] for r in cells if j < len(r)]
        minw.append(max([_units(w) for c in col for w in _unbreakable_words(c)] + [3.0]) + 1.0)
        want.append(min(max(_units(_text_of(c)) for c in col), 60.0))
    # Available width in units: about 82 average letters per 453 pt line at 11 pt, minus 2 x 6 pt column padding each.
    size, avail = None, 0.0
    for name, scale in ((None, 1.0), ("small", 1.1), ("footnotesize", 1.25)):
        avail = 82.0 * scale - ncol * 2.2 * scale
        size = name
        if sum(minw) <= avail:
            break
    extra = max(0.0, avail - sum(minw))
    desire = [max(0.0, wa - mi) for wa, mi in zip(want, minw)]
    total = sum(desire)
    final = [mi + (extra * de / total if total else extra / ncol) for mi, de in zip(minw, desire)]
    dashes = [max(3, round(f * 2)) for f in final]          # x2 for resolution; only the ratios matter
    new_sep = "|" + "|".join((":" if sp.startswith(":") else "") + "-" * d + (":" if sp.endswith(":") and len(sp) > 1 else "")
                             for sp, d in zip(seps, dashes)) + "|"
    out = [header, new_sep] + body
    if size:
        out = ["```{=latex}", "\\begingroup\\" + size, "```", ""] + out + ["", "```{=latex}", "\\endgroup", "```"]
    return out


# ------------------------------------------------------------------------------------------- per-file transform
def transform(text, current_dir, *, chapter=None, short=None, heading_shift=0, idx=None, title_override=None,
              anchor=None):
    # Volume III addition: a volume marker the source wrapped onto the next line ("... §D.5–D.8\n(Vol. I) ...") is joined to the
    # previous line (Markdown reads a single newline as a space, so nothing visible changes), so that the reference sees it and
    # gets no second marker. No line of a code block in Volume III starts with "(Vol." (checked when this was added).
    text = re.sub(r"\n(\(Vol\. I{1,2}\))", r" \1", text)
    out, in_code, block, fence = [], False, [], ""
    first_heading_done = False
    table = []
    kind = None                               # kind of the current block since the last blank line: para/list/other
    lines = text.split("\n") + [""]
    for line in lines:
        if table and not (line.lstrip().startswith("|") and not in_code):
            out.extend(retable(table))
            table = []
        if not in_code and line.lstrip().startswith("|"):
            if line.lstrip().startswith("|"):
                line = re.sub(r"\$[^$]*\$", lambda mm: mm.group(0).replace("\\|", "\\vert "), line)
                line = re.sub(r"\$([^$\n]*?=)\s+\$", r"$\1$", line)
                line = rewrite_links(line, current_dir)
                if idx is not None:
                    line = protect_and_link(line, idx)
            table.append(line)
            kind = "other"
            continue
        if not in_code and not line.strip():
            kind = None
        elif not in_code and kind is None:
            kind = "list" if re.match(r"^\s*([-*+]|\d+[.)])\s", line) else (
                "other" if line.startswith(("#", "$$", "```", "~~~")) else "para")
        elif not in_code and kind == "para" and re.match(r"^(- |\* |1\. )", line):
            out.append("")                    # transformation 8: the list starts here
            kind = "list"
        if not in_code and re.match(r"^\s*(```|~~~)", line):
            in_code, fence, block = True, line, []
            continue
        if in_code:
            if line.strip().startswith(fence.strip()[:3]) and line.strip().strip("`~") == "":
                indent = len(fence) - len(fence.lstrip())
                longest = max([len(b) - indent for b in block] + [1])
                size, skip = V1.code_size(longest, indent_pt=indent * 3.0)
                pad = " " * indent
                out.append(f"{pad}```{{=latex}}\n{pad}\\begingroup\\fontsize{{{size}}}{{{skip}}}\\selectfont\n{pad}```")
                out.append(fence)
                out.extend(block)
                out.append(line)
                out.append(f"{pad}```{{=latex}}\n{pad}\\endgroup\n{pad}```")
                in_code = False
            else:
                block.append(line)
            continue
        m = re.match(r"^(#{1,6}) (.*)$", line)
        if m:
            level, title = len(m.group(1)), m.group(2)
            if not first_heading_done and level == 1:
                first_heading_done = True
                if title_override is not None:
                    title = title_override
                elif chapter is not None:
                    title = re.sub(r"^Chapter \d+\.\s*", "", title)
                attrs = f" {{#{anchor}}}" if anchor else ""
                out.append("#" * (level + heading_shift) + " " + title + attrs)
                if short:
                    out.append(f"```{{=latex}}\n\\chaptermark{{{short}}}\n```")
                continue
            label = None
            dm = re.match(r"^(D\.\d+)\b", title)
            em = re.match(r"^Example (\d+)\.(\d+)\b", title)
            if chapter is not None and level == 3 and dm:
                label = f"ch{chapter:02d}-{dm.group(1).replace('.', '')}"
            elif chapter is not None and level == 3 and em and int(em.group(1)) == chapter:
                label = f"ch{chapter:02d}-ex{em.group(2)}"
            attrs = f" {{#{label}}}" if label else ""
            out.append("#" * min(6, level + heading_shift) + " " + title + attrs)
            continue
        line = re.sub(r"\$([^$\n]*?=)\s+\$", r"$\1$", line)
        line = rewrite_links(line, current_dir)
        if idx is not None:
            line = protect_and_link(line, idx)
        out.append(line)
    if in_code:
        raise SystemExit("unterminated code block")
    while out and out[-1] == "":
        out.pop()
    return "\n".join(out)


def build_markdown():
    idx = headings_index()
    commit, dirty = V1.git_info()
    readme = (COMP / "README.md").read_text()
    conv = readme.split("## Conventions used in every document", 1)[1].split("## Rules this companion follows", 1)[0]
    parts = ["\n".join([
        "# How to use this volume {.unnumbered #how-to-use}",
        "",
        "This PDF is generated from the editable Markdown files of the learning companion "
        "(`docs/learning_companion/`), which remain the source of truth. If the PDF and the Markdown ever "
        "disagree, the Markdown is correct and the PDF is out of date.",
        "",
        "**Contents.** Chapters 20–27 in order: noise models and statistics (20–21), thresholds and the Phase 9 "
        "investigation (22–23), correlated matching and the Phase 10 investigation (24–25), reproducibility and evidence (26), "
        "and designing follow-up investigations (27). Then Appendix A, the solutions to every exercise "
        "(try each exercise first); Appendix B, the glossary of all three volumes; Appendix C, the bibliography with the "
        "verification status of each reference.",
        "",
        "**Volumes I, II and III.** Chapters are numbered through all three volumes: Chapters 1–10 are in Volume I "
        "(*Foundations of Quantum Error Correction*, `QEC_Volume_I_Foundations.pdf`), Chapters 11–19 in Volume II "
        "(*Stabilizer Codes, Surface Codes and Decoding*, `QEC_Volume_II_Stabilizer_Surface_Decoding.pdf`), Chapters 20–27 in this "
        "volume. A reference to a section, example or exercise of Volume I is followed by the marker **(Vol. I)**, one to "
        "Volume II by **(Vol. II)**, for example \"Chapter 7 §D.6 (Vol. I)\" or \"Chapter 15 §D.5 (Vol. II)\"; these are not "
        "links, because the PDFs are separate files. References inside this volume, such as \"Chapter 22 §D.4\", are links. "
        "A bare \"Chapter N\" with N ≤ 19 also means an earlier volume; in a list of references it may instead mean a chapter "
        "of the cited book. The glossary (Appendix B) covers all three volumes; its entries name the chapter that defines each term.",
        "",
        "**Section labels.** Inside each chapter, sections keep the book's own labels A–K (A = learning objectives, …, "
        "K = references), and the theory sections are D.1, D.2, …. A reference such as \"Chapter 22 §D.4\" means "
        "section D.4 of Chapter 22.",
        "",
        "**Status of the text.** All eight chapters are drafted; every number in them is recomputed by a verification script "
        "in `docs/learning_companion/verification/` (written before each chapter's text), and every experiment the volume "
        "discusses (E3.2, E9.1–E9.4, E10.1–E10.5) is re-derived from the repository's raw `results/` files. Claims are labelled "
        "ESTABLISHED, DERIVED, SIMULATED, HYPOTHESIS or UNVERIFIED. The quality-control review of this volume is in "
        "`docs/learning_companion/03_volume_experiments/VOLUME_III_COMPLETION_REPORT.md` (not included in this PDF); "
        "it is a self-review by the authoring AI, not an independent expert review. Open questions are listed in "
        "`docs/learning_companion/05_reference_material/open_questions.md`.",
        "",
        "**What this volume does not claim.** It reports no threshold estimate (the repository's own rule did not allow one), "
        "no novelty for any result of the repository (the literature was not searched), and no hardware result: everything is "
        "about simulated noise models. The designs of Chapter 27 are plans; nothing in them was run.",
        "",
        "## Conventions used in every document",
        conv.strip(),
        "",
        f"*Build: source commit `{commit}`" + (" plus uncommitted changes to the companion" if dirty else "") +
        f"; built {datetime.date.today().isoformat()}. Build instructions: `docs/learning_companion/build/README.md`.*",
    ])]
    parts.append(f"```{{=latex}}\n\\mainmatter\n\\setcounter{{chapter}}{{{FIRST - 1}}}\n```")
    for n, (name, short) in zip(NUMBERS, CHAPTERS):
        parts.append(transform((VOL / name).read_text(), VOL, chapter=n, short=short, idx=idx, anchor=f"ch{n:02d}"))
    parts.append("```{=latex}\n\\appendix\n\\booltrue{qecappendix}\n```")
    parts.append("# Solutions to the exercises {#solutions}\n```{=latex}\n\\chaptermark{Solutions to the exercises}\n```\n\n"
                 "Solutions for Chapters 20–27, in order. The exercise numbers match the chapters.")
    for n, (name, short) in zip(NUMBERS, CHAPTERS):
        src = (VOL / "solutions" / f"ch{n:02d}_solutions.md").read_text()
        parts.append(transform(src, VOL / "solutions", heading_shift=1, idx=idx,
                               title_override=f"Chapter {n}: {short}", anchor=f"sol-ch{n:02d}"))
    parts.append(transform(GLOSSARY.read_text(), GLOSSARY.parent, idx=idx, title_override="Glossary",
                           anchor="glossary", short="Glossary"))
    parts.append(transform(BIBLIO.read_text(), BIBLIO.parent, idx=None, title_override="Bibliography",
                           anchor="bibliography", short="Bibliography"))
    return "\n\n".join(parts) + "\n", commit, dirty


def titlepage(commit, dirty):
    today = datetime.date.today().isoformat()
    return rf"""
\begin{{titlepage}}
\centering
\vspace*{{30mm}}
{{\large\scshape Quantum Error Correction\par}}
\vspace{{6mm}}
{{\Large From Fundamental Concepts to Understanding My Research Prototype\par}}
\vspace{{20mm}}
\rule{{0.6\linewidth}}{{0.6pt}}\par\vspace{{8mm}}
{{\Huge\bfseries Volume III\par}}
\vspace{{4mm}}
{{\LARGE Noise, Thresholds, Computational Experiments\par\vspace{{2mm}}and Research Interpretation\par}}
\vspace{{8mm}}
\rule{{0.6\linewidth}}{{0.6pt}}\par
\vspace{{20mm}}
{{\large Chapters 20--27, with solutions, glossary and bibliography\par}}
\vfill
{{\small
A learning companion to the QEC prototype repository. Volumes I (Chapters 1--10) and II (Chapters 11--19) are separate PDFs.\\
Text drafted by Claude (Opus 5.5); every number recomputed by the companion's verification scripts;\\
not reviewed by a human expert.\par
\vspace{{4mm}}
Draft of 2026-11-26. Built {today} from the Markdown sources at commit \texttt{{{commit}}}{" (with uncommitted companion changes)" if dirty else ""}.\par}}
\end{{titlepage}}
\frontmatter
"""


def preamble():
    """Volume I's preamble with Volume III's PDF metadata."""
    text = (BUILD / "volume1" / "preamble.tex").read_text()
    text = text.replace("% Preamble for the Volume I PDF", "% Preamble for the Volume III PDF (copied at build time from volume1/preamble.tex)")
    text = text.replace("pdftitle={Quantum Error Correction, Volume I: Foundations}",
                        "pdftitle={Quantum Error Correction, Volume III: Noise, Thresholds, Computational Experiments and Research Interpretation}")
    text = text.replace("pdfsubject={QEC learning companion, Volume I}", "pdfsubject={QEC learning companion, Volume III}")
    if "Volume III: Noise" not in text:
        raise SystemExit("volume1/preamble.tex changed: PDF title not replaced")
    # Volume III addition: TeX Gyre Pagella has the Latin-1 superscripts (¹ ² ³) but not ⁰ or ⁴-⁹. Example 24.3 writes
    # "1.06×10⁸" in prose (a "Missing character" in the first build). Map the missing superscript digits to \textsuperscript,
    # which prints the same digit raised; the source text is unchanged.
    text += "\n% Volume III: superscript digits missing from the text font\n" + "".join(
        f"\\newunicodechar{{{ch}}}{{\\textsuperscript{{{d}}}}}\n" for ch, d in zip("⁰⁴⁵⁶⁷⁸⁹", "0456789"))
    return text


def postprocess(src_tex):
    """Same LaTeX-level presentation fixes as Volume I (breakable inline code, breaks after commas in inline maths,
    over-wide display maths scaled to the line), applied by the same rules."""
    def breakable(m):
        body = m.group(1)
        body = body.replace("\\_", "\\_\\allowbreak{}").replace("/", "/\\allowbreak{}")
        body = re.sub(r"(?<=[A-Za-z0-9)])\.(?=[A-Za-z_])", lambda _m: ".\\allowbreak{}", body)
        body = body.replace("(", "(\\allowbreak{}").replace("{[}", "{[}\\allowbreak{}").replace(",\\ ", ",\\ \\allowbreak{}")
        body = body.replace(", ", ", \\allowbreak{}")
        return "\\texttt{" + body + "}"
    src_tex = re.sub(r"\\texttt\{((?:[^{}]|\{[^{}]*\})*)\}", breakable, src_tex)
    # Volume II addition: code break points become "ragged" breaks: +3em of stretch, a break, -3em. Without a break the
    # two glues cancel (no gap inside the code); with a break the stretch fills the end of the line, so a paragraph that
    # starts with a long code span can be broken (it overflowed by 24 pt). A first version used plain 1 pt stretch, which
    # opened visible gaps inside identifiers; replaced. Also: no hyphenation inside inline code (it inserted "-" into
    # identifiers such as "observ-ables").
    src_tex = src_tex.replace("\\allowbreak{}", "\\hskip0pt plus 3em\\penalty0\\hskip0pt plus -3em\\relax{}")
    src_tex = src_tex.replace("\\texttt{", "\\texttt{\\hyphenchar\\font=-1\\relax{}")
    # Volume II addition: pandoc's template starts \mainmatter right after the contents, so "How to use this volume"
    # restarted arabic page numbers at 1 (as in Volume I). Remove that first \mainmatter; the build's own \mainmatter
    # before Chapter 11 remains, so the front matter keeps roman numbers.
    first = src_tex.find("\\mainmatter\n\\chapter*{How to use this volume}")
    if first >= 0:
        src_tex = src_tex[:first] + src_tex[first + len("\\mainmatter\n"):]
    # Volume II addition: "arXiv:2103.02202" may break after the colon. ("doi:..." is turned into \url{} by pandoc's
    # bare-URI autolinking and already breaks anywhere through xurl; inserting a break there printed raw LaTeX, so the
    # first version's DOI rule was removed.)
    src_tex = re.sub(r"(?<![\\\w{])arXiv:(?=\S)", lambda m: "arXiv:\\allowbreak{}", src_tex)   # (a string replacement would read \a as a bell)
    src_tex = re.sub(r"\\\((.*?)\\\)", lambda m: "\\(" + m.group(1).replace(", ", ",\\allowbreak ") + "\\)",
                     src_tex, flags=re.S)

    def display(m):
        body = m.group(1)
        tags = re.findall(r"\\tag\{[^}]*\}", body)
        body = re.sub(r"\\tag\{[^}]*\}", "", body)
        reserve = "5em" if tags else "0pt"
        return ("\\begin{equation*}\\adjustbox{max width=\\dimexpr\\linewidth-" + reserve + "\\relax}{$\\displaystyle "
                + body.strip() + "$}" + "".join(tags) + "\\end{equation*}")
    return re.sub(r"\\\[(.*?)\\\]", display, src_tex, flags=re.S)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--keep-work", action="store_true", help="keep the combined .md, .tex and log in build/volume3/work/")
    args = ap.parse_args()
    for tool in ("pandoc", "tectonic"):
        if not shutil.which(tool):
            raise SystemExit(f"{tool} not found on PATH; see docs/learning_companion/build/README.md")
    md, commit, dirty = build_markdown()
    work = Path(tempfile.mkdtemp(prefix="qec_vol3_"))
    (work / "volume3.md").write_text(md)
    (work / "titlepage.tex").write_text(titlepage(commit, dirty))
    (work / "preamble.tex").write_text(preamble())
    meta = work / "meta.yaml"
    meta.write_text("\n".join([
        "title: 'Quantum Error Correction, Volume III: Noise, Thresholds, Computational Experiments and Research Interpretation'",
        "documentclass: book",
        "classoption: [11pt, oneside, openany]",
        "lang: en-GB",
        "mainfont: texgyrepagella",
        "mainfontoptions: [Extension=.otf, UprightFont=*-regular, BoldFont=*-bold, ItalicFont=*-italic, BoldItalicFont=*-bolditalic]",
        "mathfont: texgyrepagella-math.otf",
        "monofont: Menlo",
        "monofontoptions: [Scale=0.88]",
        "linestretch: 1.08",
        "toc-title: Contents",
        "secnumdepth: 0",
        "",
    ]))
    tex = work / "volume3.tex"
    V1.run(["pandoc", str(work / "volume3.md"), "-f", "markdown-implicit_figures+raw_tex+autolink_bare_uris", "-t", "latex", "-s",
            "--top-level-division=chapter", "--number-sections", "--toc", "--toc-depth=3",
            f"--metadata-file={meta}", f"--include-in-header={work / 'preamble.tex'}",
            f"--include-before-body={work / 'titlepage.tex'}", "-o", str(tex)])
    tex.write_text(postprocess(tex.read_text()))
    log = work / "tectonic.log"
    with open(log, "w") as fh:
        res = subprocess.run(["tectonic", "--keep-logs", "--outdir", str(work), str(tex)], stdout=fh, stderr=subprocess.STDOUT)
    if res.returncode != 0:
        print(log.read_text()[-4000:])
        raise SystemExit(f"tectonic failed; work files kept in {work}")
    shutil.copy(work / "volume3.pdf", OUT_PDF)
    info = {"pdf": OUT_PDF.name, "built": datetime.datetime.now().isoformat(timespec="seconds"),
            "source_commit": commit, "companion_uncommitted_changes": dirty,
            "pandoc": subprocess.run(["pandoc", "--version"], capture_output=True, text=True).stdout.split("\n")[0],
            "tectonic": subprocess.run(["tectonic", "--version"], capture_output=True, text=True).stdout.strip(),
            "work_dir": str(work)}
    (HERE / "build_info.json").write_text(json.dumps(info, indent=2) + "\n")
    if args.keep_work:
        dest = HERE / "work"
        if dest.exists():
            shutil.rmtree(dest)
        shutil.copytree(work, dest)
        print("work files kept in", dest)
    if (work / "volume3.log").exists():
        shutil.copy(work / "volume3.log", HERE / "last_build.log")
    print("PDF:", OUT_PDF)


if __name__ == "__main__":
    main()
