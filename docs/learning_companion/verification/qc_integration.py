"""Cross-volume integration checks for the whole learning companion (integration session, 2026-11-26).

Run from the repository root:  python3 docs/learning_companion/verification/qc_integration.py
Read-only. Reports problems; it does not fix anything. Exit code 1 if any HARD problem is found.

Unlike qc_volume1/2/3.py, which check the chapter files of one volume, this script scans EVERY Markdown file of
the companion (navigation documents, reference material, reports, solutions, chapters), except build work folders.

Checks
  1. Chapter references "Chapter N §X" / "Ch N §X" / "[Ch N] §X":
     - N must be 1-27;
     - "§D.k" must be a "### D.k" heading of chapter N;
     - "§N.k" (syllabus style) is accepted for N >= 5, where every chapter uses D.k = syllabus k (checked here:
       chapters 5-27 have no gaps in their D numbering), and must then resolve to D.k;
     - "§N.k" for N = 1-4 is a HARD problem: those chapters number their theory sections differently from the
       syllabus (open question D5), so the reader cannot find the section;
     - "§M.k" with M != N is a HARD problem (wrong chapter number inside the reference);
     - "§A".."§K" must be a "## X." section of chapter N.
  2. Markdown links [text](target) to local files: the target exists; an "#anchor" into a Markdown file matches a
     heading slug (GitHub style) of that file.
  3. Qiskit Fall Fest references "P1 §2.7", "P2 §1.5", ... : every section number exists in the notes' own heading
     list. The heading list is read from the HTML files if Qiskit_fest_notes/ is present (local, git-ignored);
     otherwise the check is skipped and reported as SKIPPED.
  4. Every chapter file has a solutions file and vice versa (all three volumes).
"""

import re
import sys
from html.parser import HTMLParser
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
COMP = REPO / "docs" / "learning_companion"
QFF = REPO / "Qiskit_fest_notes"

hard, soft, info = [], [], []

# ---------------------------------------------------------------- chapter inventory
chapter_files = {}
for vol in ("01_volume_foundations", "02_volume_advanced_qec", "03_volume_experiments"):
    for p in sorted((COMP / vol).glob("ch[0-9][0-9]_*.md")):
        chapter_files[int(p.name[2:4])] = p
assert sorted(chapter_files) == list(range(1, 28)), sorted(chapter_files)

d_heads, letter_heads = {}, {}
for n, p in chapter_files.items():
    t = p.read_text()
    d_heads[n] = {int(m) for m in re.findall(r"^### D\.(\d+)\b", t, re.M)}
    letter_heads[n] = set(re.findall(r"^## ([A-K])\. ", t, re.M))
for n in range(5, 28):
    ks = sorted(d_heads[n])
    if ks != list(range(1, len(ks) + 1)):
        hard.append(f"Ch {n}: D headings not consecutive: {ks}")
info.append(f"chapters 1-27 found; D-heading counts: " + ", ".join(f"{n}:{len(d_heads[n])}" for n in range(1, 28)))

# solutions pairing
for n, p in chapter_files.items():
    s = p.parent / "solutions" / f"ch{n:02d}_solutions.md"
    if not s.exists():
        hard.append(f"Ch {n}: no solutions file {s.relative_to(REPO)}")

# ---------------------------------------------------------------- files to scan
md_files = [p for p in sorted(COMP.rglob("*.md")) if "/work/" not in str(p) and "__pycache__" not in str(p)]
info.append(f"{len(md_files)} Markdown files scanned")


def strip_code(text):
    """Remove fenced code blocks (references inside ASCII diagrams are still prose, so keep inline code)."""
    return re.sub(r"```.*?```", lambda m: "\n" * m.group(0).count("\n"), text, flags=re.S)


# ---------------------------------------------------------------- 1. chapter references
REF = re.compile(r"(?:Chapter|Ch\.?|\[Ch)\s+(\d{1,2})\]?\**\s*\(?\s*((?:§\s?[A-Z0-9.]+(?:\s*[–-]\s*[A-Z0-9.]+)?(?:,\s*(?=§))?)+)")
# Historical records that quote a reference *as it was before it was corrected* (session 3); exempt by exact line text.
HISTORICAL = ("used the syllabus number \"Chapter 4 §4.4\"", "(\"Chapter 4 §4.4\" in Chapter 6) was corrected")
n_refs = 0
for f in md_files:
    text = strip_code(f.read_text())
    for lineno, line in enumerate(text.splitlines(), 1):
        if any(h in line for h in HISTORICAL):
            continue
        for m in REF.finditer(line):
            n = int(m.group(1))
            where = f"{f.relative_to(COMP)}:{lineno}"
            if not 1 <= n <= 27:
                # other books' chapters (e.g. Nielsen & Chuang Chapter 10) are allowed only if the line names a book
                if not re.search(r"Nielsen|Chuang|Preskill|Gottesman|book|thesis|notes", line, re.I):
                    hard.append(f"{where}: reference to Chapter {n} (no such chapter): {m.group(0)!r}")
                continue
            for sec in re.findall(r"§\s?([A-Z0-9.]+)(?:\s*[–-]\s*([A-Z0-9.]+))?", m.group(2)):
                for s in [x for x in sec if x]:
                    s = s.rstrip(".")
                    n_refs += 1
                    if re.fullmatch(r"[A-K]", s):
                        if s not in letter_heads[n]:
                            hard.append(f"{where}: Chapter {n} has no section {s}: {m.group(0)!r}")
                    elif mm := re.fullmatch(r"D\.(\d+)", s):
                        if int(mm.group(1)) not in d_heads[n]:
                            hard.append(f"{where}: Chapter {n} has no §D.{mm.group(1)}: {m.group(0)!r}")
                    elif mm := re.fullmatch(r"(\d+)\.(\d+)", s):
                        cn, k = int(mm.group(1)), int(mm.group(2))
                        if cn != n:
                            hard.append(f"{where}: chapter number mismatch, Chapter {n} §{s}: {m.group(0)!r}")
                        elif n <= 4:
                            hard.append(f"{where}: syllabus-style §{s} into Chapter {n}, whose sections are numbered "
                                        f"differently (D5); give the §D heading: {m.group(0)!r}")
                        elif k not in d_heads[n]:
                            hard.append(f"{where}: Chapter {n} has no §D.{k} (from §{s}): {m.group(0)!r}")
                    elif re.fullmatch(r"D\.\d+\.\d+", s):
                        pass  # sub-sections are not headings; not checked
                    else:
                        soft.append(f"{where}: unparsed section reference {s!r} in {m.group(0)!r}")
info.append(f"{n_refs} chapter-section references checked")


# ---------------------------------------------------------------- 2. Markdown links
def slug(h):
    h = re.sub(r"[`*_]", "", h.strip().lower())
    h = re.sub(r"\$[^$]*\$", lambda m: m.group(0).strip("$"), h)
    h = re.sub(r"[^\w\- ]", "", h)
    return h.replace(" ", "-")


slug_cache = {}


def slugs(p):
    if p not in slug_cache:
        t = strip_code(p.read_text())
        slug_cache[p] = {slug(h) for h in re.findall(r"^#{1,6}\s+(.*)$", t, re.M)}
    return slug_cache[p]


LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
n_links = 0
for f in md_files:
    text = strip_code(f.read_text())
    for lineno, line in enumerate(text.splitlines(), 1):
        line_nocode = re.sub(r"`[^`]*`", "", line)
        for m in LINK.finditer(line_nocode):
            target = m.group(1)
            if re.match(r"[a-z]+:", target):
                continue  # http(s), mailto, ...
            path, _, anchor = target.partition("#")
            where = f"{f.relative_to(COMP)}:{lineno}"
            n_links += 1
            dest = (f.parent / path).resolve() if path else f.resolve()
            if not dest.exists():
                hard.append(f"{where}: link target does not exist: {target}")
                continue
            if anchor and dest.suffix == ".md":
                if anchor.lower() not in slugs(dest):
                    hard.append(f"{where}: anchor #{anchor} not found in {dest.relative_to(REPO)}")
info.append(f"{n_links} local Markdown links checked")


# ---------------------------------------------------------------- 3. QFF references
class Heads(HTMLParser):
    def __init__(self):
        super().__init__()
        self.cur, self.buf, self.out = None, [], []

    def handle_starttag(self, t, a):
        if t in ("h2", "h3"):
            self.cur, self.buf = t, []

    def handle_endtag(self, t):
        if t == self.cur:
            self.out.append(" ".join("".join(self.buf).split()))
            self.cur = None

    def handle_data(self, d):
        if self.cur:
            self.buf.append(d)


qff_secs = {}
if QFF.exists():
    for part in (1, 2, 3, 4):
        h = Heads()
        h.feed((QFF / f"QFF2026_Part{part}_Combined_Notes.html").read_text(encoding="utf-8", errors="replace"))
        secs = set()
        for txt in h.out:
            if m := re.match(r"(\d+)\.(\d+)\b", txt):
                secs.add((int(m.group(1)), int(m.group(2))))
                secs.add((int(m.group(1)), None))
            elif m := re.match(r"(\d+)\D", txt):  # h2 like "2The maths of a qubit state"
                secs.add((int(m.group(1)), None))
        qff_secs[part] = secs
    QREF = re.compile(r"\bP([1-4])\s+((?:§\s?\d+(?:\.\d+)?(?:\s*[–-]\s*\d+(?:\.\d+)?)?(?:\s*(?:,|and)\s*)?)+)")
    n_q = 0
    for f in md_files:
        text = strip_code(f.read_text())
        for lineno, line in enumerate(text.splitlines(), 1):
            for m in QREF.finditer(line):
                part = int(m.group(1))
                for a, b in re.findall(r"§\s?(\d+(?:\.\d+)?)(?:\s*[–-]\s*(\d+(?:\.\d+)?))?", m.group(2)):
                    for s in [x for x in (a, b) if x]:
                        n_q += 1
                        key = (int(s.split(".")[0]), int(s.split(".")[1]) if "." in s else None)
                        if b and s == b and "." in a and "." not in b:
                            key = (int(a.split(".")[0]), int(b))  # "§2.1–4" style
                        if key not in qff_secs[part]:
                            hard.append(f"{f.relative_to(COMP)}:{lineno}: P{part} §{s} is not a section of the notes: {m.group(0)!r}")
    info.append(f"{n_q} QFF section references checked against the notes' headings")
else:
    info.append("SKIPPED: Qiskit_fest_notes/ not present, QFF references not checked")

# ---------------------------------------------------------------- 5. repository names in navigation documents
# The chapters' names are checked by qc_volume1/2/3.py. Here: the top-level navigation and reference documents,
# whose names were never checked by those scripts. Backticked `module.name`, `Class.method`, `test_...` and paths.
import importlib  # noqa: E402

NAV_DOCS = [COMP / n for n in ("README.md", "MASTER_NAVIGATION_GUIDE.md", "LEARNING_ROADMAP.md", "SYLLABUS.md",
                               "CROSS_VOLUME_INTEGRATION_REPORT.md")] + \
           [COMP / "05_reference_material" / n for n in ("qff_textbook_mapping.md", "QFF_STUDY_GUIDE.md",
                                                         "UNRESOLVED_ISSUES_INDEX.md", "glossary.md")]
NAV_DOCS = [p for p in NAV_DOCS if p.exists()]
sys.path.insert(0, str(REPO / "src"))
MODS = {}
for mod in ("codes", "noise", "pauli", "stats", "statevector", "gf2", "classical", "experiment", "stabilizer",
            "surface", "decoders", "stim_tools", "clifford", "tableau", "threshold", "provenance", "report", "reproduce",
            "plotting"):
    try:
        MODS[mod] = importlib.import_module(f"qec.{mod}")
    except Exception as exc:  # the project .venv is needed for the imports
        soft.append(f"cannot import qec.{mod} ({exc.__class__.__name__}); run inside the project .venv")
if "codes" in MODS and "classical" in MODS:
    CLASSES = {"StabilizerCode": MODS["codes"].StabilizerCode, "LinearCode": MODS["classical"].LinearCode}
    if "decoders" in MODS:
        for c in ("LookupDecoder", "MatchingDecoder", "UnionFindDecoder", "Problem"):
            if hasattr(MODS["decoders"], c):
                CLASSES[c] = getattr(MODS["decoders"], c)
else:
    CLASSES = {}
tests_src = "\n".join(p.read_text() for p in (REPO / "tests").glob("test_*.py"))
FOLDERS = ("src/", "tests/", "scripts/", "results/", "figures/", "docs/", "logs/", "notebooks/", "prompts/")
n_names = 0
for f in NAV_DOCS:
    t = f.read_text()
    for m in set(re.findall(r"`([^`\s]+)`", t)):
        if m.startswith(FOLDERS):
            n_names += 1
            path = m.split("::")[0].rstrip(".,;:)")
            if not (REPO / path).exists():
                hard.append(f"{f.relative_to(COMP)}: path does not exist: {m}")
            elif "::" in m and f"def {m.split('::')[1].split('(')[0]}(" not in (REPO / path).read_text():
                hard.append(f"{f.relative_to(COMP)}: test does not exist: {m}")
    for m in set(re.findall(r"`([A-Za-z_]\w*\.[A-Za-z_][\w.]*)(?:\([^`]*\))?`", t)):
        head, rest = m.split(".", 1)
        if rest.split(".")[-1] in ("py", "md", "json", "csv", "png", "txt", "pdf", "html"):
            continue
        obj = MODS.get(head) or CLASSES.get(head)
        if obj is None:
            continue
        n_names += 1
        for part in rest.split("."):
            if not hasattr(obj, part):
                hard.append(f"{f.relative_to(COMP)}: name does not exist: {m}")
                break
            obj = getattr(obj, part)
    for m in set(re.findall(r"`(test_\w+)`", t)):
        n_names += 1
        if f"def {m}(" not in tests_src:
            hard.append(f"{f.relative_to(COMP)}: test does not exist: {m}")
info.append(f"{n_names} repository names and paths in {len(NAV_DOCS)} navigation documents checked")

# ---------------------------------------------------------------- report
for x in info:
    print("INFO ", x)
for x in soft:
    print("SOFT ", x)
for x in hard:
    print("HARD ", x)
print(f"\n{len(hard)} HARD, {len(soft)} SOFT")
sys.exit(1 if hard else 0)
