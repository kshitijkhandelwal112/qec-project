"""Mechanical quality-control checks for Volume III (session 10, 2026-11-26); copied from qc_volume2.py and adapted.

Run from the repository root:  python docs/learning_companion/verification/qc_volume3.py
Read-only. Reports problems; it does not fix anything. Exit code 1 if any HARD problem is found.

Checks
  1. Structure: every chapter has sections A-K, a "Verification record", and a solutions link.
  2. Exercises: every exercise number **N.M** in a chapter has an entry **N.M** in its solutions file, and vice versa.
  3. Repository paths: every backticked path starting with a repository folder exists.
  4. Repository names: every backticked `module.name` / `Class.method` for qec modules exists (import + getattr);
     every backticked `test_...` exists in tests/.
  5. Cross-references "Chapter N §D.k" resolve to a heading in Volumes I-III (chapters from 8 on use D.k = syllabus N.k,
     so "§N.k" is checked too for N >= 8). References to chapters not yet written (22-30) are listed as SOFT notes.
  6. Equation references "(N.M)" resolve to a \\tag{N.M} somewhere in Volumes I-III.
  7. Verification scripts named in each chapter's record exist.
"""

import importlib
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
VOL = REPO / "docs" / "learning_companion" / "03_volume_experiments"
VOL2 = REPO / "docs" / "learning_companion" / "02_volume_advanced_qec"
VOL1 = REPO / "docs" / "learning_companion" / "01_volume_foundations"
chapters = sorted(VOL.glob("ch[0-9][0-9]_*.md"))
vol1_texts = {int(p.name[2:4]): p.read_text() for p in sorted(list(VOL1.glob("ch[0-9][0-9]_*.md")) + list(VOL2.glob("ch[0-9][0-9]_*.md")))}
hard, soft = [], []

texts = {int(p.name[2:4]): p.read_text() for p in chapters}
sol = {n: (VOL / "solutions" / f"ch{n:02d}_solutions.md") for n in texts}

# 1. structure
for n, t in texts.items():
    for letter in "ABCDEFGHIJK":
        if not re.search(rf"^## {letter}\. ", t, re.M):
            hard.append(f"Ch {n}: missing section {letter}")
    if "### Verification record" not in t and "## Verification record" not in t:
        hard.append(f"Ch {n}: no verification record")
    if f"solutions/ch{n:02d}_solutions.md" not in t:
        hard.append(f"Ch {n}: no link to its solutions file")

# 2. exercises vs solutions
for n, t in texts.items():
    sec_i = t.split("## I. Exercises", 1)[1].split("## J.", 1)[0] if "## I. Exercises" in t else ""
    ex = set(re.findall(rf"^\*\*({n}\.\d+)\*\*", sec_i, re.M))
    st = sol[n].read_text() if sol[n].exists() else ""
    so = set(re.findall(rf"^\*\*({n}\.\d+)\*\*", st, re.M))
    if not sol[n].exists():
        hard.append(f"Ch {n}: solutions file missing")
    for e in sorted(ex - so, key=lambda s: int(s.split('.')[1])):
        hard.append(f"Ch {n}: exercise {e} has no solution entry")
    for e in sorted(so - ex, key=lambda s: int(s.split('.')[1])):
        hard.append(f"Ch {n}: solution {e} has no exercise")
    print(f"Ch {n:2d}: {len(ex)} exercises, {len(so)} solutions")

# 3. paths
FOLDERS = ("src/", "tests/", "scripts/", "results/", "figures/", "docs/", "logs/", "notebooks/", "prompts/")
alltext = {**{f"ch{n}": t for n, t in texts.items()}, **{f"sol{n}": sol[n].read_text() for n in texts if sol[n].exists()}}
for name, t in alltext.items():
    for m in re.findall(r"`([^`\s]+)`", t):
        if m.startswith(FOLDERS):
            path = m.split("::")[0].rstrip(".,;:)")
            if not (REPO / path).exists():
                hard.append(f"{name}: path does not exist: {m}")

# 4. names
sys.path.insert(0, str(REPO / "src"))
mods = {}
for mod in ("codes", "noise", "pauli", "stats", "statevector", "gf2", "classical", "experiment", "stabilizer",
            "surface", "decoders", "stim_tools", "clifford", "tableau", "threshold", "provenance", "report", "reproduce",
            "plotting"):
    mods[mod] = importlib.import_module(f"qec.{mod}")
mods["sv"] = mods["statevector"]
classes = {"StabilizerCode": mods["codes"].StabilizerCode, "LinearCode": mods["classical"].LinearCode}
tests_src = "\n".join(p.read_text() for p in (REPO / "tests").glob("test_*.py"))
checked_names = 0
for name, t in alltext.items():
    for m in set(re.findall(r"`([A-Za-z_][\w]*\.[A-Za-z_][\w.]*)(?:\([^`]*\))?`", t)):
        head, rest = m.split(".", 1)
        if rest in ("py", "md", "json", "csv", "png", "txt"):
            continue                       # a file name such as classical.py, not an attribute
        if head in mods:
            obj = mods[head]
        elif head in classes:
            obj = classes[head]
        else:
            continue
        ok = True
        for part in rest.split("."):
            if not hasattr(obj, part):
                ok = False
                break
            obj = getattr(obj, part)
        checked_names += 1
        if not ok:
            hard.append(f"{name}: name does not exist: {m}")
    for m in set(re.findall(r"`(test_\w+)`", t)):
        checked_names += 1
        if f"def {m}(" not in tests_src:
            hard.append(f"{name}: test does not exist: {m}")
print(f"names checked: {checked_names}")

# 5. cross-references
heads = {n: set(re.findall(r"^### (D\.\d+)", t, re.M)) for n, t in {**vol1_texts, **texts}.items()}
for name, t in alltext.items():
    for ch, sec in re.findall(r"Chapter (\d+),? §(D\.\d+)", t):
        ch = int(ch)
        if ch in heads and sec not in heads[ch]:
            hard.append(f"{name}: Chapter {ch} §{sec} has no such heading")
        elif ch not in heads:
            soft.append(f"{name}: Chapter {ch} §{sec} refers to a chapter not yet written")
    for ch, sec in re.findall(r"Chapter (\d+),? §(\d+\.\d+)", t):
        ch = int(ch)
        if ch >= 8 and ch in heads:
            k = sec.split(".")[1]
            if sec.split(".")[0] != str(ch) or f"D.{k}" not in heads[ch]:
                hard.append(f"{name}: Chapter {ch} §{sec} does not map to a D heading")
        elif ch <= 7:
            soft.append(f"{name}: syllabus-style reference Chapter {ch} §{sec} (D5)")

# 6. equations
tags = set(re.findall(r"\\tag\{(\d+\.\d+)\}", "\n".join(list(texts.values()) + list(vol1_texts.values()))))
for name, t in alltext.items():
    for ref in set(re.findall(r"(?<![\w.])\((\d{1,2}\.\d{1,2})\)", t)):
        if int(ref.split(".")[0]) in heads and ref not in tags:
            # numbers like (0.1) or decimals in prose are excluded by requiring a chapter number 1-10
            soft.append(f"{name}: equation reference ({ref}) has no \\tag")
print(f"equation tags in Volumes I-III: {len(tags)}")

# 7. verification scripts named
for n, t in texts.items():
    for s in re.findall(r"verification/(\w+\.py)", t):
        if not (REPO / "docs/learning_companion/verification" / s).exists():
            hard.append(f"Ch {n}: verification script missing: {s}")

print("\nHARD problems:" if hard else "\nNo HARD problems.")
for h in hard:
    print("  HARD", h)
print(f"\nSOFT notes ({len(soft)}):")
for s_ in sorted(set(soft)):
    print("  SOFT", s_)
sys.exit(1 if hard else 0)
