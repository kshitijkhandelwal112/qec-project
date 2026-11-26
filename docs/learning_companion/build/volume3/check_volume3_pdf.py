"""Check the generated Volume III PDF against its Markdown sources.

Run from the repository root after building:

    python3 docs/learning_companion/build/volume3/check_volume3_pdf.py

Copy-and-adapt of build/volume2/check_volume2_pdf.py (decision L36); the same checks with Volume III's numbers, and H12
extended to Volume II references. Uses the PDFKit helper volume1/pdftool.swift (compiled on the fly with swiftc).
Writes build/volume3/check_report.txt and exits 1 if a HARD problem is found.

HARD checks (H1-H8 as in Volume I, adapted; H9-H13 new)
  H1  Chapters 20-27, the eight solution sections, the glossary and the bibliography appear in the PDF outline, in order.
  H2/H3  Every heading, paragraph, list item, table cell and code line of every source file is found in the page text of
      its part (normalised; maths removed before comparison).
  H4  Every \\tag{N.M} of Chapter N appears as "(N.M)" in the text of Chapter N.
  H5  Every exercise number of every chapter appears in Appendix A, and the number of exercises equals the number of
      solution entries for each chapter.
  H6  No raw LaTeX in the page text.
  H7  No text within 10 pt of the paper edge.
  H8  The LaTeX log has no "Missing character", no undefined references, no "multiply defined" labels.
  H9  Chapter numbering: the first page of each chapter shows "Chapter N" with N = 20..27, in order.
  H10 Every internal link annotation of the PDF has a destination (no dangling links).
  H11 Every in-volume reference "Chapter N §D.k" / "Chapter N, Example N.m" (N = 20-27) of the sources became a link
      in the intermediate Markdown, and the number of link annotations in the PDF is at least that number.
  H12 Every Volume I reference "Chapter N §..." / "Chapter N, Example/Exercise ..." (N = 1-10) in the sources is followed
      by "(Vol. I)" in the PDF text, and every Volume II reference (N = 11-19) by "(Vol. II)" (counted separately); no marker
      is doubled ("(Vol. I) (Vol. I)") or placed inside a section range ("§D.2 (Vol. I)–D.3"). (Added after the first build
      printed 20 doubled markers.)
  H13 The PDF's table of contents lists chapters 20-27 with page numbers that match the outline.
SOFT checks (reported for a human look)
  S1 Overfull boxes in the log (amount, .tex line and a snippet of the source text).  S2 Nearly empty pages.
  S3 Items matched with one word differing.  S4 Text in the margin (not clipped).  S5 Items confirmed by eye.
  S6 Items found only after removing spaces (a word or URL broken across lines).
  S7 Table cells whose words are all present in the part but not in order (a wrapped cell is extracted after its row);
     these need a look at the page.
"""

import json
import re
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "volume1"))
import build_volume3 as B  # noqa: E402
import check_volume1_pdf as C1  # noqa: E402  (reused: norm, plain)

PDF = B.OUT_PDF
LOG = HERE / "last_build.log"
REPORT = HERE / "check_report.txt"
hard, soft, info = [], [], []
# Items whose text is on the page but which PDF text extraction returns out of order. In the ASCII "F. Visual summary" code
# blocks of Chapters 25 and 26, PDFKit extracts the left-hand label column ("PLAN ... POST HOC LIMITS") as one run before the
# text to its right, so the label and its line end up further apart than the search window. Both lines were looked at on the
# rendered pages (PDF pages 77 and 88; printed 68 and 79, build of 2026-11-26): complete, not clipped, legible (small).
CONFIRMED_BY_EYE = {
    "Ch 25": ["post hoc e10 4 ours sinter s 13"],
    "Ch 26": ["limits passing tests miss c7 summarise c12 break"],
}


def tool():
    exe = Path(tempfile.gettempdir()) / "qec_pdftool"
    src = HERE.parent / "volume1" / "pdftool.swift"
    if not exe.exists() or exe.stat().st_mtime < src.stat().st_mtime:
        subprocess.run(["swiftc", "-O", "-o", str(exe), str(src)], check=True)
    return exe


def _strip_marks(s):
    """Remove combining marks (e.g. the macron of \\bar X) by a space. PDF text extraction fuses such a mark with the preceding word
    ("Try" + bar -> "Trȳ"), and NFKC would then compose it into a new letter. Applied to sources and PDF alike."""
    import unicodedata
    return "".join(" " if unicodedata.category(ch) == "Mn" else ch for ch in unicodedata.normalize("NFD", s))


def norm(s, join_hyphens=True):
    return C1.norm(_strip_marks(s), join_hyphens)


def plain(md):
    # "`TICK`s": inline code directly followed by letters prints as one word ("TICKs"); join them before Volume I's rule
    # (code spans are paired left to right; a first version used a look-ahead and paired the wrong backticks)
    md = re.sub(r"`([^`\n]*)`(?=([A-Za-z])?)", lambda m: m.group(1) if m.group(2) else "`" + m.group(1) + "`", md)
    return C1.norm(_strip_marks(C1.plain(md)))


def source_items(path, is_titled_part):
    """(kind, text) items of a Markdown file, as in Volume I's checker."""
    items, in_code, para, in_math = [], False, [], False
    for line in path.read_text().split("\n"):
        if not in_code and line.strip().startswith("$$") and not (line.strip().endswith("$$") and len(line.strip()) > 2):
            in_math = not in_math
            continue
        if in_math:
            continue
        if line.strip().startswith("```"):
            in_code = not in_code
            if para:
                items.append(("para", " ".join(para))); para = []
            continue
        if in_code:
            if line.strip():
                items.append(("code", line))
            continue
        if not line.strip():
            if para:
                items.append(("para", " ".join(para))); para = []
            continue
        if line.startswith("#"):
            if para:
                items.append(("para", " ".join(para))); para = []
            if is_titled_part and line.startswith("# "):
                continue
            h = re.sub(r"^#+ ", "", line)
            items.append(("heading", re.sub(r"^Chapter \d+\.\s*", "", h)))
        elif line.startswith("|"):
            if para:
                items.append(("para", " ".join(para))); para = []
            if not re.match(r"^\|[-:| ]+\|$", line.strip()):
                items.append(("row", line))
        elif re.match(r"^\s*([-*]|\d+\.)\s", line):
            if para:
                items.append(("para", " ".join(para))); para = []
            para = [line]
        elif line.strip() == "---":
            continue
        else:
            para.append(line)
    if para:
        items.append(("para", " ".join(para)))
    return items


def find_subseq(words, toks, positions, max_gap=10):
    for start in positions.get(words[0], []):
        j, ok = start, True
        for w in words[1:]:
            nxt = next((q for q in range(j + 1, min(len(toks), j + 2 + max_gap)) if toks[q] == w), None)
            if nxt is None:
                ok = False
                break
            j = nxt
        if ok:
            return True
    return False


def find_window(words, toks, positions, slack=0):
    need = Counter(words)
    rare = min(need, key=lambda w: len(positions.get(w, [])))
    width = 6 * len(words) + 60
    for c in positions.get(rare, []):
        win = Counter(toks[max(0, c - width):c + width])
        if sum(max(0, n - win[w]) for w, n in need.items()) <= slack:
            return True
    return False


def main():
    exe = tool()
    t = tempfile.mkdtemp()
    subprocess.run([str(exe), "text", str(PDF), f"{t}/pages.json"], check=True)
    pages = json.loads(Path(f"{t}/pages.json").read_text())
    outline = [l.split("\t", 2) for l in subprocess.run([str(exe), "outline", str(PDF)], capture_output=True, text=True, check=True).stdout.splitlines()]
    extents = [l.split("\t") for l in subprocess.run([str(exe), "extents", str(PDF)], capture_output=True, text=True, check=True).stdout.splitlines()]
    links = [l.split("\t") for l in subprocess.run([str(exe), "links", str(PDF)], capture_output=True, text=True, check=True).stdout.splitlines()]
    pinfo = dict(l.split("\t") for l in subprocess.run([str(exe), "info", str(PDF)], capture_output=True, text=True, check=True).stdout.splitlines())
    npages, W = int(pinfo["pages"]), float(pinfo["width_pt"])
    info.append(f"PDF: {PDF.name}, {npages} pages, {W:.0f} x {float(pinfo['height_pt']):.0f} pt; outline entries: {len(outline)}")
    page_norm = [norm(p) for p in pages]
    page_norm_split = [norm(p, join_hyphens=False) for p in pages]

    # H1
    top = [(int(p), re.sub(r"^(\d+|[A-Z]) ", "", title)) for d, p, title in outline if d == "0"]
    info.append("Top-level outline: " + "; ".join(f"p{p} {title}" for p, title in top))
    expected = [re.sub(r"^Chapter \d+\.\s*", "", (B.VOL / n).read_text().split("\n")[0][2:]) for n, _ in B.CHAPTERS]
    titles = [title for _, title in top]
    pos = 0
    for e in expected + ["Solutions to the exercises", "Glossary", "Bibliography"]:
        hit = [i for i, tt in enumerate(titles) if i >= pos and norm(e) in norm(tt)]
        if not hit:
            hard.append(f"H1 outline: missing or out of order: {e}")
        else:
            pos = hit[0] + 1
    sol_titles = [title for d, p, title in outline if d == "1" and re.match(r"(\S+ )?Chapter \d+: ", title)]
    sol_nums = [int(re.search(r"Chapter (\d+):", s).group(1)) for s in sol_titles]
    if sol_nums != B.NUMBERS:
        hard.append(f"H1 outline: solution sections {sol_nums}, expected {B.NUMBERS}")
    starts = [p for p, _ in top]

    def page_range(k):
        return starts[k], (starts[k + 1] - 1 if k + 1 < len(starts) else npages)

    def text_of(k, split=False):
        a, b = page_range(k)
        return " ".join((page_norm_split if split else page_norm)[a - 1:b])

    chapter_k = {n: next(k for k, (_, tt) in enumerate(top) if norm(e) in norm(tt)) for n, e in zip(B.NUMBERS, expected)}
    sol_k = next(k for k, (_, tt) in enumerate(top) if "solutions to the exercises" in norm(tt))
    gk = next(k for k, (_, tt) in enumerate(top) if norm(tt) == "glossary")
    bk = next(k for k, (_, tt) in enumerate(top) if norm(tt) == "bibliography")

    # H9: printed chapter numbers on the first page of each chapter
    for n in B.NUMBERS:
        first = pages[starts[chapter_k[n]] - 1]
        if not re.search(rf"\bChapter\s+{n}\b", first):
            hard.append(f"H9 first page of chapter {n} (PDF page {starts[chapter_k[n]]}) does not show 'Chapter {n}'")
    info.append("H9: chapter numbers printed on the first page of each chapter: " +
                ", ".join(str(n) for n in B.NUMBERS if re.search(rf"\bChapter\s+{n}\b", pages[starts[chapter_k[n]] - 1])))

    # H2/H3
    sources = [(B.VOL / n, chapter_k[num], f"Ch {num}", False) for num, (n, _) in zip(B.NUMBERS, B.CHAPTERS)]
    sources += [(B.VOL / "solutions" / f"ch{num:02d}_solutions.md", sol_k, f"Sol {num}", True) for num in B.NUMBERS]
    sources += [(B.GLOSSARY, gk, "Glossary", True), (B.BIBLIO, bk, "Bibliography", True)]
    total, tolerant = 0, []
    joined_hits, wrapped_cells = [], []
    for path, k, name, titled in sources:
        toks, toks2 = text_of(k).split(), text_of(k, split=True).split()
        joined = "".join(toks)
        positions, positions2 = {}, {}
        for i_, w in enumerate(toks):
            positions.setdefault(w, []).append(i_)
        for i_, w in enumerate(toks2):
            positions2.setdefault(w, []).append(i_)
        for kind, raw in source_items(path, titled):
            total += 1
            if kind == "code":
                chunks = [norm(raw)]
            elif kind == "row":
                no_math = re.sub(r"\$[^$]*\$", " ", raw)
                chunks = [plain(c) for c in re.split(r"(?<!\\)\|", no_math.strip().strip("|"))]
            else:
                chunks = [plain(raw)]
            probes = []
            for probe in chunks:
                words = probe.split()
                if words:
                    probes += [" ".join(words)] if len(words) <= 12 else [" ".join(words[:8]), " ".join(words[-8:])]
            for pr in probes:
                w_ = pr.split()
                found = any(find_subseq(w_, t_, p_) or find_window(w_, t_, p_) for t_, p_ in ((toks, positions), (toks2, positions2)))
                if not found and len(w_) >= 6 and any(find_window(w_, t_, p_, slack=1) for t_, p_ in ((toks, positions), (toks2, positions2))):
                    tolerant.append(f"{name}: {pr!r}")
                    found = True
                if not found and "".join(w_) in joined:
                    joined_hits.append(f"{name}: {pr!r}")      # a word broken by a line break (e.g. a long URL)
                    found = True
                if not found and kind == "row" and all(w in positions or w in positions2 for w in w_):
                    wrapped_cells.append(f"{name}: {pr!r}")    # wrapped table cell, extracted after the row
                    found = True
                if not found and any(pr.startswith(c) for c in CONFIRMED_BY_EYE.get(name, [])):
                    soft.append(f"S5 confirmed by eye (see CONFIRMED_BY_EYE): {name}: {pr!r}")
                    found = True
                if not found:
                    hard.append(f"H3 {name}: {kind} not found: {raw.strip()[:110]!r} (probe {pr!r})")
                    break
    info.append(f"H3: {total} source items compared; {len(tolerant)} matched with one word differing (S3)")
    soft.extend(f"S3 one word differs (glyph merge or extraction): {x}" for x in tolerant)
    soft.extend(f"S6 found only with spaces removed (word broken across lines, e.g. a URL): {x}" for x in joined_hits)
    soft.extend(f"S7 table cell found word by word but not in order (wrapped cell extracted after its row): {x}"
                for x in wrapped_cells)
    info.append(f"H3 fallbacks: {len(joined_hits)} items matched with spaces removed (S6), {len(wrapped_cells)} table cells "
                "matched word by word (S7); both listed for a human look")

    # H4
    ntags = 0
    for n, (name, _) in zip(B.NUMBERS, B.CHAPTERS):
        tags = re.findall(r"\\tag\{(\d+\.\d+)\}", (B.VOL / name).read_text())
        a, b = page_range(chapter_k[n])
        raw = " ".join(pages[a - 1:b])
        ntags += len(tags)
        for tg in tags:
            if f"({tg})" not in raw:
                hard.append(f"H4 Ch {n}: equation tag ({tg}) not found")
    info.append(f"H4: {ntags} equation tags checked")

    # H5: exercise numbers in Appendix A, and exercise count = solution count per chapter
    a, b = page_range(sol_k)
    sol_raw = " ".join(pages[a - 1:b])
    counts = []
    for n, (name, _) in zip(B.NUMBERS, B.CHAPTERS):
        sec = (B.VOL / name).read_text().split("## I. Exercises", 1)[1].split("## J.", 1)[0]
        exs = re.findall(rf"^\*\*({n}\.\d+)\*\*", sec, re.M)
        sols = re.findall(rf"^\*\*({n}\.\d+)\*\*", (B.VOL / "solutions" / f"ch{n:02d}_solutions.md").read_text(), re.M)
        counts.append(f"{n}: {len(exs)}/{len(sols)}")
        if exs != sols:
            hard.append(f"H5 chapter {n}: exercises {exs} vs solutions {sols}")
        for ex in exs:
            if not re.search(rf"(?<![\d.]){re.escape(ex)}(?![\d])", sol_raw):
                hard.append(f"H5 exercise {ex} not found in Appendix A")
    info.append("H5: exercises/solutions per chapter " + ", ".join(counts))

    # H6
    patterns = [r"\\[A-Za-z]{2,}", r"\$", r"\^\{", r"_\{", r"\{aligned\}", r"\?\?", r"\\begin", r"\\\\"]
    allowed = re.compile(r"between \$…\$ and \$\$…\$\$")
    # Text inside the sources' code blocks may legitimately contain "_{" or "\\" (e.g. "s_{r-1}", f-strings): a hit is
    # accepted when the whitespace-delimited token around it occurs verbatim in a source code block.
    code_text = []
    for path in [B.VOL / n for n, _ in B.CHAPTERS] + [B.VOL / "solutions" / f"ch{n:02d}_solutions.md" for n in B.NUMBERS]:
        code_text += re.findall(r"```[^\n]*\n(.*?)```", path.read_text(), re.S)
    code_text = " ".join(code_text)
    in_code_ok = 0
    for pno, p in enumerate(pages, start=1):
        p = allowed.sub(" ", re.sub(r"\s+", " ", p))
        for pat in patterns:
            for m in re.finditer(pat, p):
                a_ = p.rfind(" ", 0, m.start()) + 1
                b_ = p.find(" ", m.end())
                token = p[a_:b_ if b_ >= 0 else len(p)]
                if token and token in code_text:
                    in_code_ok += 1
                    continue
                hard.append(f"H6 page {pno}: {pat!r} in {p[max(0, m.start() - 40):m.end() + 40]!r}")
    info.append(f"H6: {in_code_ok} LaTeX-like tokens accepted because they occur verbatim in a source code block")

    # H7 / S4
    left, right = 25 / 25.4 * 72, W - 25 / 25.4 * 72
    for row in extents:
        pno, minx, maxx = int(row[0]), float(row[1]), float(row[2])
        where = f"page {pno}: text from x={minx:.1f} to {maxx:.1f} pt (text block {left:.1f}-{right:.1f}, paper 0-{W:.0f})"
        if minx < 10 or maxx > W - 10:
            hard.append(f"H7 {where}: {row[5] if len(row) > 5 else ''!r}")
        elif minx < left - 3 or maxx > right + 3:
            soft.append(f"S4 into the margin, {where}: {row[5] if len(row) > 5 else ''!r}")

    # H8 / S1
    log = LOG.read_text(errors="replace") if LOG.exists() else ""
    for m in re.finditer(r"Missing character: There is no (.) \(U\+([0-9A-F]+)\)", log):
        hard.append(f"H8 missing glyph {m.group(1)} U+{m.group(2)}")
    for m in re.finditer(r"LaTeX Warning: (Reference|Citation) [^\n]*undefined", log):
        hard.append(f"H8 {m.group(0)}")
    for m in re.finditer(r"LaTeX Warning: Label [^\n]*multiply defined", log):
        hard.append(f"H8 {m.group(0)}")
    over = re.findall(r"Overfull \\hbox \(([\d.]+)pt too wide\)[^\n]*lines? (\d+)", log)
    big = [(float(x), y) for x, y in over if float(x) > 1.0]
    info.append(f"S1 overfull hboxes: {len(over)} in total, {len(big)} wider than 1pt, "
                f"{sum(1 for x, _ in big if x > 5)} wider than 5pt")
    tex_lines = []
    wd = json.loads((HERE / "build_info.json").read_text()).get("work_dir", "")
    texf = Path(wd) / "volume3.tex"
    if texf.exists():
        tex_lines = texf.read_text().split("\n")
    for amount, line in sorted(big, reverse=True)[:40]:
        snippet = tex_lines[int(line) - 1][:90] if tex_lines and int(line) <= len(tex_lines) else ""
        soft.append(f"S1 overfull {amount:.1f}pt at .tex line {line}: {snippet!r}")

    # H10: dangling links; H11: in-volume references became links
    total_links = sum(int(r[1]) for r in links)
    dangling = sum(int(r[2]) for r in links)
    if dangling:
        hard.append(f"H10 {dangling} link annotations without a destination")
    md = B.build_markdown()[0]
    n_xref = len(re.findall(r"\]\(#ch2[0-7]-(?:D\d+|ex\d+)\)", md))
    src_refs = 0
    idx = B.headings_index()
    for n, (name, _) in zip(B.NUMBERS, B.CHAPTERS):
        for f in (B.VOL / name, B.VOL / "solutions" / f"ch{n:02d}_solutions.md"):
            for line in f.read_text().split("\n"):
                parts = re.split(r"(`[^`]*`|\$\$?[^$]*\$\$?|\[[^\]]*\]\([^)]*\))", line)
                for i_, p in enumerate(parts):
                    if i_ % 2:
                        continue
                    for m in B.XREF.finditer(p):
                        k_ = int(m.group(1))
                        if k_ in idx and ((m.group(3) and m.group(3) in idx[k_][0]) or
                                          (m.group(4) and int(m.group(4)) == k_ and f"D.{m.group(5)}" in idx[k_][0]) or
                                          (m.group(7) == "Example" and m.group(8) in idx[k_][1])):
                            src_refs += 1
    if n_xref < src_refs:
        hard.append(f"H11 only {n_xref} in-volume reference links for {src_refs} references in the chapters and solutions")
    if total_links < n_xref:
        hard.append(f"H11 PDF has {total_links} link annotations, fewer than the {n_xref} reference links")
    info.append(f"H10/H11: {total_links} link annotations, {dangling} dangling; {src_refs} in-volume references in chapters "
                f"and solutions, {n_xref} reference links in the whole intermediate document (glossary included)")

    # H12: Volume I and Volume II markers
    n_src = {"I": 0, "II": 0}
    for n, (name, _) in zip(B.NUMBERS, B.CHAPTERS):
        for f in (B.VOL / name, B.VOL / "solutions" / f"ch{n:02d}_solutions.md"):
            for line in f.read_text().split("\n"):
                parts = re.split(r"(`[^`]*`|\$\$?[^$]*\$\$?|\[[^\]]*\]\([^)]*\))", line)
                for i_, p in enumerate(parts):
                    if i_ % 2:
                        continue
                    for m in B.XREF.finditer(p):
                        k_ = int(m.group(1))
                        if 1 <= k_ <= 19 and (m.group(2) or m.group(6)):
                            n_src["I" if k_ <= 10 else "II"] += 1
    body = " ".join(pages[starts[chapter_k[B.NUMBERS[0]]] - 1:starts[gk] - 1])
    n_pdf = {"I": len(re.findall(r"\(Vol\.\s*I\)", body)), "II": len(re.findall(r"\(Vol\.\s*II\)", body))}
    for v in ("I", "II"):
        if n_pdf[v] < n_src[v]:
            hard.append(f"H12 {n_src[v]} Volume {v} references in the sources but only {n_pdf[v]} '(Vol. {v})' markers in the PDF")
    flat = re.sub(r"\s+", " ", body)
    doubled = re.findall(r"\(Vol\. (I{1,2})\) \(Vol\. \1\)", flat)
    split_range = re.findall(r"§D\.\d+ \(Vol\. I{1,2}\)[–-]D\.\d+", flat)
    if doubled or split_range:
        hard.append(f"H12 {len(doubled)} doubled volume markers and {len(split_range)} markers inside a section range (e.g. '§D.2 (Vol. I)–D.3')")
    info.append(f"H12: doubled markers {len(doubled)}, markers inside a range {len(split_range)} (both must be 0)")
    info.append(f"H12: Volume I references {n_src['I']}, '(Vol. I)' markers {n_pdf['I']}; Volume II references {n_src['II']}, "
                f"'(Vol. II)' markers {n_pdf['II']}")

    # H13: contents pages list each chapter with the outline's page number (printed page labels: arabic from chapter 20)
    contents = " ".join(pages[:starts[0]])
    first_main = starts[chapter_k[B.NUMBERS[0]]]
    for n in B.NUMBERS:
        printed = starts[chapter_k[n]] - first_main + 1
        title_words = norm(expected[n - B.FIRST]).split()[:3]
        if not re.search(rf"{n}\s+.*?{printed}", re.sub(r"\s+", " ", contents)) or " ".join(title_words) not in norm(contents):
            hard.append(f"H13 contents: chapter {n} ('{' '.join(title_words)}', printed page {printed}) not found")
    info.append("H13: contents checked for chapters " + ", ".join(map(str, B.NUMBERS)))

    # S2
    for pno, p in enumerate(pages, start=1):
        if 0 < len(p.strip()) < 120 and pno > 3:
            soft.append(f"S2 page {pno} has very little text: {p.strip()[:80]!r}")

    lines = info + [""] + (["HARD problems:"] + hard if hard else ["No HARD problems."]) + [""] + [f"SOFT notes ({len(soft)}):"] + soft
    REPORT.write_text("\n".join(lines) + "\n")
    print("\n".join(lines[:80]))
    if len(lines) > 80:
        print(f"... ({len(lines) - 80} more lines in {REPORT.name})")
    sys.exit(1 if hard else 0)


if __name__ == "__main__":
    main()
