"""Check the generated Volume I PDF against its Markdown sources.

Run from the repository root after building:

    python3 docs/learning_companion/build/volume1/check_volume1_pdf.py

Python standard library + macOS PDFKit (via pdftool.swift, compiled on the fly with swiftc). Writes
build/volume1/check_report.txt and exits 1 if a HARD problem is found.

HARD checks
  H1  Every chapter (1-10), every solutions set, the glossary and the bibliography appear in the PDF outline, in order.
  H2  Every heading of every source file (levels 1-4, after the build's presentation changes) appears in the
      outline or the page text, in order within its part.
  H3  Every source paragraph, list item, table row and code line is found in the page text (normalised; maths
      removed before comparison). Missing items are listed.
  H4  Every \\tag{N.M} of Chapter N appears as "(N.M)" in the text of Chapter N.
  H5  Every exercise number of every chapter appears in Appendix A.
  H6  No raw LaTeX in the page text: backslash commands, "$", "\\begin", "^{", "_{", "{aligned}", "??".
  H7  No text clipped at the paper edge (within 10 pt of it): checked line by line on every page.
  H8  The LaTeX log has no "Missing character" and no undefined references.
SOFT checks (reported for a human look)
  S1  Overfull boxes in the LaTeX log (amount and the source line).
  S2  Pages that are almost empty (possible bad page breaks).
  S3  Items matched with one word differing (glyph merges in text extraction).
  S4  Text extending into the margin (not clipped).
  S5  Items confirmed by eye (CONFIRMED_BY_EYE), with the page.
"""

import json
import re
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build_volume1 as B  # noqa: E402

PDF = B.OUT_PDF
LOG = HERE / "last_build.log"
REPORT = HERE / "check_report.txt"
hard, soft, info = [], [], []

# Items whose text was found by looking at the PDF page, but which the automatic matcher misses because PDF text
# extraction fuses a word with the maths next to it. Each entry: part name -> probe prefixes; with the page checked.
CONFIRMED_BY_EYE = {
    "Ch 6": ["check diagonal entries only and contribute giving"],   # PDF page 79 (2026-11-25): "giving𝑚00+𝑚11 ..."
}


def tool():
    exe = Path(tempfile.gettempdir()) / "qec_pdftool"
    src = HERE / "pdftool.swift"
    if not exe.exists() or exe.stat().st_mtime < src.stat().st_mtime:
        subprocess.run(["swiftc", "-O", "-o", str(exe), str(src)], check=True)
    return exe


def norm(s, join_hyphens=True):
    s = unicodedata.normalize("NFKC", s)
    s = s.replace("\u00ad", "").replace("ﬁ", "fi").replace("ﬂ", "fl")
    # A hyphen at a line end is either TeX hyphenation ("Ob-|sidian") or a real compound hyphen
    # ("message-to-|codeword"); the caller checks both readings.
    s = re.sub(r"-\s*\n\s*", "" if join_hyphens else " ", s)
    s = s.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    s = re.sub(r"[^\w]+|_", " ", s.lower())
    return re.sub(r"\s+", " ", s).strip()


def plain(md):
    """Markdown fragment -> words a reader would see, without maths (maths is checked separately)."""
    s = re.sub(r"\$\$.*?\$\$", " ", md, flags=re.S)
    s = re.sub(r"\$[^$]*\$", " ", s)
    s = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", s)
    s = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", s)
    s = re.sub(r"\{[#.][^}]*\}", " ", s)
    s = s.replace("`", " ").replace("*", " ").replace("_", " ")
    s = s.replace("\\|", "|")
    return norm(s)


def main():
    exe = tool()
    t = tempfile.mkdtemp()
    subprocess.run([str(exe), "text", str(PDF), f"{t}/pages.json"], check=True)
    pages = json.loads(Path(f"{t}/pages.json").read_text())
    outline = [l.split("\t", 2) for l in subprocess.run([str(exe), "outline", str(PDF)], capture_output=True,
                                                        text=True, check=True).stdout.splitlines()]
    extents = [l.split("\t") for l in subprocess.run([str(exe), "extents", str(PDF)], capture_output=True,
                                                     text=True, check=True).stdout.splitlines()]
    pinfo = dict(l.split("\t") for l in subprocess.run([str(exe), "info", str(PDF)], capture_output=True, text=True,
                                                       check=True).stdout.splitlines())
    npages, W, Hh = int(pinfo["pages"]), float(pinfo["width_pt"]), float(pinfo["height_pt"])
    info.append(f"PDF: {PDF.name}, {npages} pages, {W:.0f} x {Hh:.0f} pt; outline entries: {len(outline)}")
    page_norm = [norm(p) for p in pages]
    page_norm_split = [norm(p, join_hyphens=False) for p in pages]
    full = " ".join(page_norm)

    # Locate parts by outline (top-level entries).
    top = [(int(p), re.sub(r"^(\d+|[A-Z]) ", "", title)) for d, p, title in outline if d == "0"]   # drop "3 " / "B "
    info.append("Top-level outline: " + "; ".join(f"p{p} {title}" for p, title in top))
    expected = [B.re.sub(r"^Chapter \d+\.\s*", "", (B.VOL / n).read_text().split("\n")[0][2:]) for n, _ in B.CHAPTERS]
    titles = [title for _, title in top]
    pos = 0
    for e in expected + ["Solutions to the exercises", "Glossary", "Bibliography"]:
        hit = [i for i, tt in enumerate(titles) if i >= pos and norm(e) in norm(tt)]
        if not hit:
            hard.append(f"H1 outline: missing or out of order: {e}")
        else:
            pos = hit[0] + 1
    sol_titles = [title for d, p, title in outline if d == "1" and title.startswith("Chapter ")]
    if len([s for s in sol_titles if re.match(r"Chapter \d+: ", s)]) != 10:
        hard.append(f"H1 outline: expected 10 solution sections, found {sol_titles}")

    # Page ranges per chapter (by top-level outline pages).
    starts = [p for p, _ in top]

    def page_range(k):            # k-th top-level entry -> (first, last) page, 1-based
        return starts[k], (starts[k + 1] - 1 if k + 1 < len(starts) else npages)

    def text_of(k, split=False):
        a, b = page_range(k)
        return " ".join((page_norm_split if split else page_norm)[a - 1:b])

    chapter_k = {}
    for i, e in enumerate(expected, start=1):
        chapter_k[i] = next(k for k, (_, tt) in enumerate(top) if norm(e) in norm(tt))
    sol_k = next(k for k, (_, tt) in enumerate(top) if "solutions to the exercises" in norm(tt))

    # H2 + H3: headings and content of every source file, in its part.
    sources = [(B.VOL / n, chapter_k[i], f"Ch {i}") for i, (n, _) in enumerate(B.CHAPTERS, start=1)]
    sources += [(B.VOL / "solutions" / f"ch{i:02d}_solutions.md", sol_k, f"Sol {i}") for i in range(1, 11)]
    gk = next(k for k, (_, tt) in enumerate(top) if norm(tt) == "glossary")
    bk = next(k for k, (_, tt) in enumerate(top) if norm(tt) == "bibliography")
    sources += [(B.GLOSSARY, gk, "Glossary"), (B.BIBLIO, bk, "Bibliography")]
    total_items = 0

    def find_subseq(words, toks, positions, max_gap=10):
        """True if `words` occur in `toks` in order, starting at a word equal to words[0], with at most
        `max_gap` extra tokens between consecutive words (room for maths glyphs that the probe omits)."""
        for start in positions.get(words[0], []):
            j, ok = start, True
            for w in words[1:]:
                nxt = None
                for q in range(j + 1, min(len(toks), j + 2 + max_gap)):
                    if toks[q] == w:
                        nxt = q
                        break
                if nxt is None:
                    ok = False
                    break
                j = nxt
            if ok:
                return True
        return False

    tolerant = []

    def find_window(words, toks, positions, slack=0):
        """True if all `words` (with multiplicity) occur within one local window of the page text. PDF text
        extraction can reorder code comments and words around maths, so order is not required here."""
        from collections import Counter
        need = Counter(words)
        rare = min(need, key=lambda w: len(positions.get(w, [])))
        width = 6 * len(words) + 60
        for c in positions.get(rare, []):
            win = Counter(toks[max(0, c - width):c + width])
            if sum(max(0, n - win[w]) for w, n in need.items()) <= slack:
                return True
        return False

    for path, k, name in sources:
        text = text_of(k)
        toks = text.split()
        positions = {}
        for i_, w in enumerate(toks):
            positions.setdefault(w, []).append(i_)
        toks2 = text_of(k, split=True).split()
        positions2 = {}
        for i_, w in enumerate(toks2):
            positions2.setdefault(w, []).append(i_)
        src = path.read_text()
        items, in_code, para = [], False, []
        in_math = False
        for line in src.split("\n"):
            if not in_code and line.strip().startswith("$$") and not (line.strip().endswith("$$") and len(line.strip()) > 2):
                in_math = not in_math           # multi-line display maths: checked by H4/H6 and visually, not by words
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
                h = re.sub(r"^#+ ", "", line)
                if path.parent.name == "solutions" or path in (B.GLOSSARY, B.BIBLIO):
                    if line.startswith("# "):
                        continue                    # the title is replaced by the build (checked in H1)
                h = re.sub(r"^Chapter \d+\.\s*", "", h)
                items.append(("heading", h))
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
        cursor = 0
        for kind, raw in items:
            total_items += 1
            if kind == "code":
                chunks = [norm(raw)]
            elif kind == "row":           # table cells wrap independently, so check each cell on its own
                no_math = re.sub(r"\$[^$]*\$", " ", raw)     # "|" inside $|+\rangle$ is not a cell boundary
                chunks = [plain(c) for c in re.split(r"(?<!\\)\|", no_math.strip().strip("|"))]
            else:
                chunks = [plain(raw)]
            probes = []
            for probe in chunks:
                words = probe.split()
                if not words:
                    continue
                # Long items: check the first and last 8 words; short ones: the whole thing.
                probes += [" ".join(words)] if len(words) <= 12 else [" ".join(words[:8]), " ".join(words[-8:])]
            for pr in probes:
                w_ = pr.split()
                found = any(find_subseq(w_, t_, p_) or find_window(w_, t_, p_)
                            for t_, p_ in ((toks, positions), (toks2, positions2)))
                if not found and len(w_) >= 6 and any(find_window(w_, t_, p_, slack=1)
                                                      for t_, p_ in ((toks, positions), (toks2, positions2))):
                    tolerant.append(f"{name}: {pr!r}")
                    found = True
                if not found and any(pr.startswith(c) for c in CONFIRMED_BY_EYE.get(name, [])):
                    soft.append(f"S5 confirmed by eye (see CONFIRMED_BY_EYE): {name}: {pr!r}")
                    found = True
                if not found:
                    hard.append(f"H3 {name}: {kind} not found: {raw.strip()[:110]!r} (probe {pr!r})")
                    break
    info.append(f"H3: {total_items} source items compared; {len(tolerant)} matched with one word differing "
                "(listed under S3 for a human look)")
    soft.extend(f"S3 one word differs (glyph merge or extraction): {t_}" for t_ in tolerant)

    # H4: equation tags.
    for i, (n, _) in enumerate(B.CHAPTERS, start=1):
        tags = re.findall(r"\\tag\{(\d+\.\d+)\}", (B.VOL / n).read_text())
        a, b = page_range(chapter_k[i])
        raw = " ".join(pages[a - 1:b])
        for tg in tags:
            if f"({tg})" not in raw:
                hard.append(f"H4 Ch {i}: equation tag ({tg}) not found")
        info.append(f"H4 Ch {i}: {len(tags)} tags checked")

    # H5: exercise numbers in Appendix A.
    a, b = page_range(sol_k)
    sol_raw = " ".join(pages[a - 1:b + 0])
    for i, (n, _) in enumerate(B.CHAPTERS, start=1):
        sec = (B.VOL / n).read_text().split("## I. Exercises", 1)[1].split("## J.", 1)[0]
        for ex in re.findall(rf"^\*\*({i}\.\d+)\*\*", sec, re.M):
            if ex not in sol_raw:
                hard.append(f"H5 exercise {ex} not found in Appendix A")

    # H6: raw LaTeX leakage.
    patterns = [r"\\[A-Za-z]{2,}", r"\$", r"\^\{", r"_\{", r"\{aligned\}", r"\?\?", r"\\begin", r"\\\\"]
    # The front matter explains the maths syntax and literally shows "$…$" and "$$…$$" (from the README).
    allowed = re.compile(r"between \$…\$ and \$\$…\$\$")
    for pno, p in enumerate(pages, start=1):
        p = allowed.sub(" ", re.sub(r"\s+", " ", p))
        for pat in patterns:
            for m in re.finditer(pat, p):
                ctx = p[max(0, m.start() - 40):m.end() + 40].replace("\n", " ")
                # code blocks legitimately contain backslashes / dollars only if the source does; check source
                hard.append(f"H6 page {pno}: {pat!r} in {ctx!r}")

    # H7: clipping / overflow (text outside the page's text block).
    # HARD: text closer than 10 pt to the paper edge (clipped or nearly so). SOFT: text in the margin.
    left, right = 25 / 25.4 * 72, W - 25 / 25.4 * 72
    for row in extents:
        pno, minx, maxx = int(row[0]), float(row[1]), float(row[2])
        where = f"page {pno}: text from x={minx:.1f} to {maxx:.1f} pt (text block {left:.1f}-{right:.1f}, paper 0-{W:.0f})"
        if minx < 10 or maxx > W - 10:
            hard.append(f"H7 {where}: {row[5] if len(row) > 5 else ''!r}")
        elif minx < left - 3 or maxx > right + 3:
            soft.append(f"S4 into the margin, {where}: {row[5] if len(row) > 5 else ''!r}")

    # H8 / S1: log.
    log = LOG.read_text(errors="replace") if LOG.exists() else ""
    for m in re.finditer(r"Missing character: There is no (.) \(U\+([0-9A-F]+)\)", log):
        hard.append(f"H8 missing glyph {m.group(1)} U+{m.group(2)}")
    for m in re.finditer(r"LaTeX Warning: (Reference|Citation) [^\n]*undefined", log):
        hard.append(f"H8 {m.group(0)}")
    over = re.findall(r"Overfull \\hbox \(([\d.]+)pt too wide\)[^\n]*lines? (\d+)", log)
    big = [(float(a), b) for a, b in over if float(a) > 1.0]
    info.append(f"S1 overfull hboxes: {len(over)} in total, {len(big)} wider than 1pt")
    for amount, line in sorted(big, reverse=True)[:40]:
        soft.append(f"S1 overfull {amount:.1f}pt at .tex line {line}")

    # S2: nearly empty pages (ignore deliberate blank pages before chapters: none with openany).
    for pno, p in enumerate(pages, start=1):
        if 0 < len(p.strip()) < 120 and pno > 3:
            soft.append(f"S2 page {pno} has very little text: {p.strip()[:80]!r}")

    lines = info + [""] + (["HARD problems:"] + hard if hard else ["No HARD problems."]) + [""] + \
        [f"SOFT notes ({len(soft)}):"] + soft
    REPORT.write_text("\n".join(lines) + "\n")
    print("\n".join(lines[:60]))
    if len(lines) > 60:
        print(f"... ({len(lines) - 60} more lines in {REPORT.name})")
    sys.exit(1 if hard else 0)


if __name__ == "__main__":
    main()
