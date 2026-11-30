"""Build the Volume I PDF from the companion's Markdown sources.

The Markdown files are the source of truth and are never modified. This script assembles them, in order, into one
temporary Markdown document, converts it with pandoc to LaTeX, and typesets it with Tectonic.

Run from the repository root:

    python3 docs/learning_companion/build/volume1/build_volume1.py            # build the PDF
    python3 docs/learning_companion/build/volume1/build_volume1.py --keep-work # also keep the .md/.tex/.log

Requires: pandoc (3.x) and tectonic on PATH. Python standard library only.
Output: docs/learning_companion/build/QEC_Volume_I_Foundations.pdf (tracked in git; see build/README.md), plus build_info.json.

Transformations applied to the Markdown (presentation only; no wording is changed):
  1. Chapter titles lose their "Chapter N." prefix (LaTeX prints "Chapter N" itself; the chapter order guarantees
     the same numbers). Each chapter gets a short running-header title and an anchor.
  2. Every heading below the chapter title keeps its own label (A.-K., D.4, Example 8.2, ...) and is not
     re-numbered, so the book's cross-references ("Chapter 8 §D.4") match what is printed.
  3. Solution files become sections of Appendix A; their headings move down one level.
  4. Links between companion files become internal links where the target is in the PDF; links to files that are
     not in the PDF are printed as their text followed by the file path, so nothing is lost.
  5. "Chapter N §D.k" references (and "Chapter N §N.k" for Chapters 8-10) in running text become internal links.
     A bare "Chapter N" is not linked, because in references it often means another book's chapter.
  6. Each code block is wrapped in a font-size group chosen from its longest line, so that it fits the page.
  7. The one image path is made absolute.
  8. (Added 2026-11-26, integration session 15, open item D10; ported from the Volume II build.) Lists written directly
     under a line of text (no blank line; Obsidian shows them as lists, pandoc would merge them into the paragraph) get
     a blank line before their first item. Only items starting with "- ", "* " or "1. " that follow a paragraph line
     are affected. At the LaTeX level, pandoc's early \\mainmatter before "How to use this volume" is removed, so the
     front matter keeps roman page numbers (the build's own \\mainmatter before Chapter 1 remains).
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
VOL = COMP / "01_volume_foundations"
OUT_PDF = BUILD / "QEC_Volume_I_Foundations.pdf"

CHAPTERS = [
    ("ch01_probability_and_failure_rates.md", "Errors as random events"),
    ("ch02_repetition_code.md", "The repetition code"),
    ("ch03_gf2_linear_algebra.md", "Arithmetic with bits: GF(2)"),
    ("ch04_linear_codes_hamming.md", "Linear codes and the Hamming code"),
    ("ch05_qubits_for_qec.md", "Qubits for error correction"),
    ("ch06_gates_and_paulis.md", "Gates and Pauli operators"),
    ("ch07_quantum_noise.md", "Quantum noise"),
    ("ch08_three_qubit_code.md", "The three-qubit bit-flip code"),
    ("ch09_shor_code.md", "The Shor code"),
    ("ch10_measuring_logical_error_rate.md", "Measuring a logical error rate"),
]
GLOSSARY = COMP / "05_reference_material" / "glossary.md"
BIBLIO = COMP / "05_reference_material" / "bibliography.md"

# Code-block font sizes (pt, baselineskip) by longest line. A4 with 25 mm margins gives 453 pt of text width;
# Menlo's advance width is 0.602 em, so a line of n characters at size s needs 0.602*s*n pt.
TEXT_WIDTH_PT = 453.0
MENLO_EM = 0.602
SIZES = [(9.0, 11.0), (8.0, 9.8), (7.0, 8.6), (6.5, 8.0), (6.0, 7.4), (5.5, 6.8)]


def code_size(longest, indent_pt=0.0):
    for size, skip in SIZES:
        if MENLO_EM * size * longest <= TEXT_WIDTH_PT - indent_pt - 2:
            return size, skip
    return SIZES[-1]


def run(cmd, **kw):
    print("+", " ".join(str(c) for c in cmd), flush=True)
    return subprocess.run(cmd, check=True, **kw)


def git_info():
    try:
        commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=REPO, capture_output=True,
                                text=True, check=True).stdout.strip()
        dirty = subprocess.run(["git", "status", "--porcelain", "--", str(COMP.relative_to(REPO))], cwd=REPO,
                               capture_output=True, text=True, check=True).stdout.strip() != ""
        return commit, dirty
    except Exception:
        return "unknown", True


# ------------------------------------------------------------------------------------------- link handling
def anchor_for(target, current_dir):
    """Internal anchor for a companion file included in the PDF, else None."""
    path = (current_dir / target.split("#")[0]).resolve() if not target.startswith("#") else None
    if path is None:
        return None
    for i, (name, _) in enumerate(CHAPTERS, start=1):
        if path == (VOL / name).resolve():
            return f"#ch{i:02d}"
        if path == (VOL / "solutions" / f"ch{i:02d}_solutions.md").resolve():
            return f"#sol-ch{i:02d}"
    if path == GLOSSARY.resolve():
        return "#glossary"
    if path == BIBLIO.resolve():
        return "#bibliography"
    if path == (VOL / "VOLUME_I_COMPLETION_REPORT.md").resolve():
        return None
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
    """chapter number -> set of D.k labels present, for cross-reference links."""
    idx = {}
    for i, (name, _) in enumerate(CHAPTERS, start=1):
        idx[i] = set(re.findall(r"^### (D\.\d+)\b", (VOL / name).read_text(), re.M))
    return idx


XREF = re.compile(r"Chapter (\d{1,2})(,? §(D\.\d+)| §(\d+)\.(\d+))?")


def link_xrefs(segment, idx, current_chapter):
    def repl(m):
        n = int(m.group(1))
        if not 1 <= n <= 10:
            return m.group(0)
        d = m.group(3)
        if m.group(4):                         # syllabus style "§8.4" -> D.4 for Chapters 8-10
            if int(m.group(4)) == n and n >= 8:
                d = f"D.{m.group(5)}"
            else:
                return m.group(0)
        if d and d in idx.get(n, set()):
            return f"[{m.group(0)}](#ch{n:02d}-{d.replace('.', '')})"
        # A bare "Chapter N" can mean another book's chapter (e.g. Nielsen & Chuang, Chapter 10): not linked.
        return m.group(0)
    return XREF.sub(repl, segment)


def protect_and_link(line, idx, current_chapter):
    """Apply link_xrefs only outside inline code, maths and existing links."""
    parts = re.split(r"(`[^`]*`|\$\$?[^$]*\$\$?|\[[^\]]*\]\([^)]*\))", line)
    return "".join(p if i % 2 else link_xrefs(p, idx, current_chapter) for i, p in enumerate(parts))


# ------------------------------------------------------------------------------------------- per-file transform
def transform(text, current_dir, *, chapter=None, short=None, heading_shift=0, idx=None, title_override=None,
              anchor=None):
    out, in_code, block, fence = [], False, [], ""
    lines = text.split("\n")
    first_heading_done = False
    kind = None                               # transformation 8: kind of the current block since the last blank line
    for line in lines:
        if not in_code:
            if not line.strip():
                kind = None
            elif kind is None:
                kind = "list" if re.match(r"^\s*([-*+]|\d+[.)])\s", line) else (
                    "other" if line.startswith(("#", "$$", "```", "~~~", "|")) else "para")
            elif kind == "para" and re.match(r"^(- |\* |1\. )", line):
                out.append("")                # transformation 8: the list starts here
                kind = "list"
        if not in_code and re.match(r"^\s*(```|~~~)", line):
            in_code, fence, block = True, line, []
            continue
        if in_code:
            if line.strip().startswith(fence.strip()[:3]) and line.strip().strip("`~") == "":
                indent = len(fence) - len(fence.lstrip())
                longest = max([len(b) - indent for b in block] + [1])
                size, skip = code_size(longest, indent_pt=indent * 3.0)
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
                new = "#" * (level + heading_shift) + " " + title + attrs
                out.append(new)
                if short:
                    out.append(f"```{{=latex}}\n\\chaptermark{{{short}}}\n```")
                continue
            label = None
            dm = re.match(r"^(D\.\d+)\b", title)
            if chapter is not None and level == 3 and dm:
                label = f"ch{chapter:02d}-{dm.group(1).replace('.', '')}"
            attrs = f" {{#{label}}}" if label else ""
            out.append("#" * min(6, level + heading_shift) + " " + title + attrs)
            continue
        if line.lstrip().startswith("|"):
            # In a pipe table, "\|" is Markdown's escaped pipe. Inside maths pandoc would pass it to LaTeX, where
            # "\|" means a double bar. Write the single bar the source means as \vert (same glyph as "|").
            line = re.sub(r"\$[^$]*\$", lambda m: m.group(0).replace("\\|", "\\vert "), line)
        # "$\bar X = $ `XXX`": pandoc needs no space before a closing "$" (Obsidian tolerates it). Remove only that
        # space; the maths is unchanged.
        line = re.sub(r"\$([^$\n]*?=)\s+\$", r"$\1$", line)
        line = rewrite_links(line, current_dir)
        if idx is not None:
            line = protect_and_link(line, idx, chapter)
        line = line.replace("](../figures/", f"]({(COMP / 'figures').as_posix()}/")
        out.append(line)
    if in_code:
        raise SystemExit("unterminated code block")
    return "\n".join(out)


def build_markdown():
    idx = headings_index()
    commit, dirty = git_info()
    parts = []
    # Front matter: an unnumbered chapter written for the PDF from the companion README's conventions section.
    readme = (COMP / "README.md").read_text()
    conv = readme.split("## Conventions used in every document", 1)[1].split("## Rules this companion follows", 1)[0]
    vol_readme = (VOL / "README.md").read_text()
    status = vol_readme.split('"Drafted, verified" means:', 1)[1]
    status = '"Drafted, verified" means:' + status.split("**Volume I is complete", 1)[0]
    parts.append("\n".join([
        "# How to use this volume {.unnumbered #how-to-use}",
        "",
        "This PDF is generated from the editable Markdown files of the learning companion "
        "(`docs/learning_companion/`), which remain the source of truth. If the PDF and the Markdown ever "
        "disagree, the Markdown is correct and the PDF is out of date.",
        "",
        "**Contents.** Chapters 1–10 in order; Appendix A, the solutions to every exercise (try each exercise first); "
        "Appendix B, the glossary; Appendix C, the bibliography with the verification status of each reference.",
        "",
        "**Section labels.** Chapters are numbered 1–10. Inside each chapter, sections keep the book's own labels "
        "A–K (A = learning objectives, …, K = references), and the theory sections are D.1, D.2, …. A reference such "
        "as \"Chapter 8 §D.4\" therefore means section D.4 of Chapter 8; in this PDF such references are links.",
        "",
        "**Status of the text.** " + status.strip().replace("`../verification/`",
            "`docs/learning_companion/verification/`").replace("`../05_reference_material/open_questions.md`",
            "`docs/learning_companion/05_reference_material/open_questions.md`"),
        "",
        "## Conventions used in every document",
        conv.strip(),
        "",
        f"*Build: source commit `{commit}`" + (" plus uncommitted changes to the companion" if dirty else "") +
        f"; built {datetime.date.today().isoformat()}. Build instructions: `docs/learning_companion/build/README.md`.*",
    ]))
    parts.append("```{=latex}\n\\mainmatter\n```")
    for i, (name, short) in enumerate(CHAPTERS, start=1):
        src = (VOL / name).read_text()
        parts.append(transform(src, VOL, chapter=i, short=short, idx=idx, anchor=f"ch{i:02d}"))
    parts.append("```{=latex}\n\\appendix\n\\booltrue{qecappendix}\n```")
    parts.append("# Solutions to the exercises {#solutions}\n```{=latex}\n\\chaptermark{Solutions to the exercises}\n```\n\n"
                 "Solutions for Chapters 1–10, in order. Each set is followed by the next chapter's; "
                 "the exercise numbers match the chapters.")
    for i, (name, short) in enumerate(CHAPTERS, start=1):
        src = (VOL / "solutions" / f"ch{i:02d}_solutions.md").read_text()
        parts.append(transform(src, VOL / "solutions", heading_shift=1, idx=idx,
                               title_override=f"Chapter {i}: {short}", anchor=f"sol-ch{i:02d}"))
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
{{\Huge\bfseries Volume I\par}}
\vspace{{4mm}}
{{\LARGE Foundations of Quantum Error Correction\par}}
\vspace{{8mm}}
\rule{{0.6\linewidth}}{{0.6pt}}\par
\vspace{{20mm}}
{{\large Chapters 1--10, with solutions, glossary and bibliography\par}}
\vfill
{{\small
A learning companion to the QEC prototype repository.\\
Text drafted by Claude (Opus 5.5); every number recomputed by the companion's verification scripts;\\
not reviewed by a human expert.\par
\vspace{{4mm}}
Draft of 2026-11-25. Built {today} from the Markdown sources at commit \texttt{{{commit}}}{" (with uncommitted companion changes)" if dirty else ""}.\par}}
\end{{titlepage}}
\frontmatter
"""


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--keep-work", action="store_true", help="keep the combined .md, .tex and log in build/volume1/work/")
    args = ap.parse_args()
    for tool in ("pandoc", "tectonic"):
        if not shutil.which(tool):
            raise SystemExit(f"{tool} not found on PATH; see docs/learning_companion/build/README.md")
    md, commit, dirty = build_markdown()
    work = Path(tempfile.mkdtemp(prefix="qec_vol1_"))
    (work / "volume1.md").write_text(md)
    (work / "titlepage.tex").write_text(titlepage(commit, dirty))
    meta = work / "meta.yaml"
    meta.write_text("\n".join([
        "title: 'Quantum Error Correction, Volume I: Foundations'",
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
    tex = work / "volume1.tex"
    run(["pandoc", str(work / "volume1.md"), "-f", "markdown-implicit_figures+raw_tex+autolink_bare_uris", "-t", "latex", "-s",
         "--top-level-division=chapter", "--number-sections", "--toc", "--toc-depth=3",
         f"--metadata-file={meta}", f"--include-in-header={HERE / 'preamble.tex'}",
         f"--include-before-body={work / 'titlepage.tex'}", "-o", str(tex)])
    # Allow line breaks inside inline code (paths, test names) after "_", "/", "." and "::", without a hyphen.
    # Presentation only: the characters printed are unchanged.
    src_tex = tex.read_text()
    def breakable(m):
        body = m.group(1)
        body = body.replace("\\_", "\\_\\allowbreak{}").replace("/", "/\\allowbreak{}")
        body = re.sub(r"(?<=[A-Za-z0-9)])\.(?=[A-Za-z_])", lambda _m: ".\\allowbreak{}", body)
        body = body.replace("(", "(\\allowbreak{}").replace("{[}", "{[}\\allowbreak{}").replace(",\\ ", ",\\ \\allowbreak{}")
        body = body.replace(", ", ", \\allowbreak{}")
        return "\\texttt{" + body + "}"
    src_tex = re.sub(r"\\texttt\{((?:[^{}]|\{[^{}]*\})*)\}", breakable, src_tex)   # pandoc writes [ as {[}
    # Inline maths: allow a break after a comma (long lists such as "00000, 00111, ..."); the text is unchanged.
    src_tex = re.sub(r"\\\((.*?)\\\)", lambda m: "\\(" + m.group(1).replace(", ", ",\\allowbreak ") + "\\)",
                     src_tex, flags=re.S)
    # Display maths: shrink an equation only if it is wider than the line; keep its \tag outside the box.
    def display(m):
        body = m.group(1)
        tags = re.findall(r"\\tag\{[^}]*\}", body)
        body = re.sub(r"\\tag\{[^}]*\}", "", body)
        reserve = "5em" if tags else "0pt"
        return ("\\begin{equation*}\\adjustbox{max width=\\dimexpr\\linewidth-" + reserve + "\\relax}{$\\displaystyle "
                + body.strip() + "$}" + "".join(tags) + "\\end{equation*}")
    src_tex = re.sub(r"\\\[(.*?)\\\]", display, src_tex, flags=re.S)
    # Transformation 8 (LaTeX level): pandoc's template starts \mainmatter right after the contents, so "How to use this
    # volume" restarted arabic page numbers at 1. Remove that first \mainmatter; the build's own one before Chapter 1 stays.
    first = src_tex.find("\\mainmatter\n\\chapter*{How to use this volume}")
    if first < 0:
        raise SystemExit("expected pandoc's \\mainmatter before 'How to use this volume' (transformation 8)")
    src_tex = src_tex[:first] + src_tex[first + len("\\mainmatter\n"):]
    tex.write_text(src_tex)
    # pandoc's template puts \tableofcontents inside the front matter already (after include-before-body).
    log = work / "tectonic.log"
    with open(log, "w") as fh:
        res = subprocess.run(["tectonic", "--keep-logs", "--outdir", str(work), str(tex)], stdout=fh,
                             stderr=subprocess.STDOUT)
    if res.returncode != 0:
        print(log.read_text()[-4000:])
        raise SystemExit(f"tectonic failed; work files kept in {work}")
    shutil.copy(work / "volume1.pdf", OUT_PDF)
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
    for f in ("volume1.log",):
        if (work / f).exists():
            shutil.copy(work / f, HERE / "last_build.log")
    print("PDF:", OUT_PDF)


if __name__ == "__main__":
    main()
