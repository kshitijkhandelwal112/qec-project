"""Build the Volume II PDF (Chapters 11-19) from the companion's Markdown sources.

Copy-and-adapt of build/volume1/build_volume1.py (decision L36): the Volume I build is left unchanged, and its design is
reused. The page layout, fonts, headings, symbol mappings and hyperlink style come from volume1/preamble.tex (read at
build time, only the PDF title metadata is replaced); the code-block sizing, git information and command runner are
imported from build_volume1.py. The Markdown files are the source of truth and are never modified.

Run from the repository root:

    python3 docs/learning_companion/build/volume2/build_volume2.py             # build the PDF
    python3 docs/learning_companion/build/volume2/build_volume2.py --keep-work # also keep the .md/.tex/.log

Requires: pandoc (3.x) and tectonic on PATH. Python standard library only.
Output: docs/learning_companion/build/QEC_Volume_II_Stabilizer_Surface_Decoding.pdf (tracked in git; see build/README.md), plus build_info.json.

Transformations (presentation only; no sentence, number, equation or claim is changed or dropped):
  1-4, 6. As in Volume I: chapter titles lose "Chapter N." (LaTeX prints the number; the counter starts at 11); section
     labels A-K, D.k, Example N.m are kept and not re-numbered; solution files become sections of Appendix A; links
     between companion files become internal links or the file path; code blocks get a font size that fits the page;
     "$... = $" is read as "$... =$"; "\\|" inside table maths prints as a single bar.
  5'. Cross-references. "Chapter N §D.k" and "Chapter N, Example N.m" for N = 11-19 become internal links ("Chapter 16
     §16.6" style is read as §D.6). The same references with N = 1-10 point into Volume I, which is a separate PDF: the
     build appends the marker "(Vol. I)" after them (not a link). A bare "Chapter N" is never changed, as in Volume I,
     because it may name another book's chapter; the front matter explains that chapters 1-10 are in Volume I.
  7. Links to Volume I chapter files are printed as "label (Volume I, Chapter N)".
  8. Lists written directly under a line of text (no blank line; Obsidian shows them as lists, pandoc would merge them
     into the paragraph) get a blank line before their first item. Only items starting with "- ", "* " or "1. " that
     follow a paragraph line are affected, so wrapped sentences such as "(b) ..." or "+ 8,685,305" stay text.
  9. Pipe tables: the separator row is rewritten so that pandoc's column widths follow the contents (the sources use
     equal "---" separators, which gave every column the same width and made wide numeric tables overlap); tables with
     8 or more columns are set one size smaller (\small). Cell contents are unchanged.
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
VOL = COMP / "02_volume_advanced_qec"
VOL1 = COMP / "01_volume_foundations"
OUT_PDF = BUILD / "QEC_Volume_II_Stabilizer_Surface_Decoding.pdf"
sys.path.insert(0, str(BUILD / "volume1"))
import build_volume1 as V1  # noqa: E402  (reused: code_size, run, git_info)

FIRST = 11
CHAPTERS = [
    ("ch11_stabilizer_formalism.md", "The stabilizer formalism"),
    ("ch12_check_matrices.md", "Check matrices and the symplectic product"),
    ("ch13_css_and_steane.md", "CSS codes and the Steane code"),
    ("ch14_stabilizer_simulation.md", "Stabilizer simulation and Stim"),
    ("ch15_stim_language.md", "Stim's language"),
    ("ch16_rotated_surface_code.md", "The rotated surface code"),
    ("ch17_detection_events.md", "Detection events"),
    ("ch18_decoding_problem.md", "Decoding I"),
    ("ch19_matching_and_union_find.md", "Decoding II"),
]
NUMBERS = list(range(FIRST, FIRST + len(CHAPTERS)))
GLOSSARY = COMP / "05_reference_material" / "glossary.md"
BIBLIO = COMP / "05_reference_material" / "bibliography.md"
VOL1_CHAPTERS = sorted(p.name for p in VOL1.glob("ch[0-9][0-9]_*.md"))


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


def volume1_chapter(target, current_dir):
    path = (current_dir / target.split("#")[0]).resolve()
    for name in VOL1_CHAPTERS:
        if path == (VOL1 / name).resolve():
            return int(name[2:4])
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
        n1 = volume1_chapter(target, current_dir)
        if n1:
            return f"{label} (Volume I, Chapter {n1})"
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


XREF = re.compile(r"Chapter (\d{1,2})(?:(,? §(D\.\d+)| §(\d+)\.(\d+))|(,? (Example|Exercise|Figure|Theorem) (\d+\.\d+)))?")


def link_xrefs(segment, idx):
    def repl(m):
        n = int(m.group(1))
        whole = m.group(0)
        if 1 <= n <= 10:
            # Volume I: mark specific references only (a bare "Chapter N" may be another book's chapter).
            return whole + " (Vol. I)" if (m.group(2) or m.group(6)) else whole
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
    size, the table is set in \small or \footnotesize. Pandoc turns the dash counts into relative column widths."""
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
    vol_readme = (VOL / "README.md").read_text()
    status = '"Drafted, verified"' + vol_readme.split('"Drafted, verified"', 1)[1].split("Conventions carried over", 1)[0]
    carried = "Conventions carried over" + vol_readme.split("Conventions carried over", 1)[1].split("**Chapter groups", 1)[0]
    fix = lambda s: (s.replace("`../verification/`", "`docs/learning_companion/verification/`")
                     .replace("`../05_reference_material/open_questions.md`",
                              "`docs/learning_companion/05_reference_material/open_questions.md`"))
    parts = ["\n".join([
        "# How to use this volume {.unnumbered #how-to-use}",
        "",
        "This PDF is generated from the editable Markdown files of the learning companion "
        "(`docs/learning_companion/`), which remain the source of truth. If the PDF and the Markdown ever "
        "disagree, the Markdown is correct and the PDF is out of date.",
        "",
        "**Contents.** Chapters 11–19 in order (repository Phases 5–8); Appendix A, the solutions to every exercise "
        "(try each exercise first); Appendix B, the glossary of both volumes; Appendix C, the bibliography with the "
        "verification status of each reference.",
        "",
        "**Volume I and Volume II.** Chapters are numbered through both volumes: Chapters 1–10 are in Volume I "
        "(*Foundations of Quantum Error Correction*, a separate PDF, `QEC_Volume_I_Foundations.pdf`), Chapters 11–19 in this "
        "volume. A reference to a section, example or exercise of Volume I is followed by the marker **(Vol. I)**, "
        "for example \"Chapter 6 §D.5 (Vol. I)\"; it is not a link, because the two PDFs are separate files. "
        "References inside this volume, such as \"Chapter 16 §D.6\", are links. A bare \"Chapter N\" with N ≤ 10 also "
        "means Volume I; in a list of references it may instead mean a chapter of the cited book. The glossary "
        "(Appendix B) covers both volumes; its entries name the chapter that defines each term.",
        "",
        "**Section labels.** Inside each chapter, sections keep the book's own labels A–K (A = learning objectives, …, "
        "K = references), and the theory sections are D.1, D.2, …. A reference such as \"Chapter 16 §D.6\" means "
        "section D.6 of Chapter 16.",
        "",
        "**Status of the text.** " + fix(status.strip()) + " The quality-control review of this volume is in "
        "`docs/learning_companion/02_volume_advanced_qec/VOLUME_II_COMPLETION_REPORT.md` (not included in this PDF); "
        "it is a self-review by the authoring AI, not an independent expert review.",
        "",
        fix(carried.strip()),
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
                 "Solutions for Chapters 11–19, in order. The exercise numbers match the chapters.")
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
{{\Huge\bfseries Volume II\par}}
\vspace{{4mm}}
{{\LARGE Stabilizer Codes, Surface Codes and Decoding\par}}
\vspace{{8mm}}
\rule{{0.6\linewidth}}{{0.6pt}}\par
\vspace{{20mm}}
{{\large Chapters 11--19, with solutions, glossary and bibliography\par}}
\vfill
{{\small
A learning companion to the QEC prototype repository. Volume I (Chapters 1--10) is a separate PDF.\\
Text drafted by Claude (Opus 5.5); every number recomputed by the companion's verification scripts;\\
not reviewed by a human expert.\par
\vspace{{4mm}}
Draft of 2026-11-26. Built {today} from the Markdown sources at commit \texttt{{{commit}}}{" (with uncommitted companion changes)" if dirty else ""}.\par}}
\end{{titlepage}}
\frontmatter
"""


def preamble():
    """Volume I's preamble with Volume II's PDF metadata."""
    text = (BUILD / "volume1" / "preamble.tex").read_text()
    text = text.replace("% Preamble for the Volume I PDF", "% Preamble for the Volume II PDF (copied at build time from volume1/preamble.tex)")
    text = text.replace("pdftitle={Quantum Error Correction, Volume I: Foundations}",
                        "pdftitle={Quantum Error Correction, Volume II: Stabilizer Codes, Surface Codes and Decoding}")
    text = text.replace("pdfsubject={QEC learning companion, Volume I}", "pdfsubject={QEC learning companion, Volume II}")
    if "Volume II: Stabilizer" not in text:
        raise SystemExit("volume1/preamble.tex changed: PDF title not replaced")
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
    ap.add_argument("--keep-work", action="store_true", help="keep the combined .md, .tex and log in build/volume2/work/")
    args = ap.parse_args()
    for tool in ("pandoc", "tectonic"):
        if not shutil.which(tool):
            raise SystemExit(f"{tool} not found on PATH; see docs/learning_companion/build/README.md")
    md, commit, dirty = build_markdown()
    work = Path(tempfile.mkdtemp(prefix="qec_vol2_"))
    (work / "volume2.md").write_text(md)
    (work / "titlepage.tex").write_text(titlepage(commit, dirty))
    (work / "preamble.tex").write_text(preamble())
    meta = work / "meta.yaml"
    meta.write_text("\n".join([
        "title: 'Quantum Error Correction, Volume II: Stabilizer Codes, Surface Codes and Decoding'",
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
    tex = work / "volume2.tex"
    V1.run(["pandoc", str(work / "volume2.md"), "-f", "markdown-implicit_figures+raw_tex+autolink_bare_uris", "-t", "latex", "-s",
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
    shutil.copy(work / "volume2.pdf", OUT_PDF)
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
    if (work / "volume2.log").exists():
        shutil.copy(work / "volume2.log", HERE / "last_build.log")
    print("PDF:", OUT_PDF)


if __name__ == "__main__":
    main()
