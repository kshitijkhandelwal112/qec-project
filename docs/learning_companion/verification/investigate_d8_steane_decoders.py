"""Open question D8: why do joint and separate decoding of the Steane code fail on the same number of errors at every weight?

Run from the repository root:  python docs/learning_companion/verification/investigate_d8_steane_decoders.py
Read-only: imports the repository; writes nothing. Exits 1 if a check fails. Deterministic.

Setting: code-capacity noise, Steane [[7,1,3]], all 4^7 = 16,384 Pauli errors listed.
  joint     codes.steane_code()'s lookup table (lightest Pauli error per syndrome, repository tie-break)
  separate  two Hamming(7,4) decoders: X correction from the Z-check half, Z correction from the X-check half

Idea tested (hypothesis written before running): a decoder that applies correction C for syndrome s succeeds exactly on
the errors in the coset C*S (S = stabilizer group, 64 strings). If, for every syndrome where the two decoders choose
different logical classes, the two cosets contain the same number of strings of each weight, then the two decoders fail
on the same number of errors of each weight, and have the same failure probability under any noise in which a Pauli
error's probability depends only on its weight (as for depolarizing noise, (p/3)^w (1-p)^(n-w)).
"""

import itertools
import sys
from collections import Counter

import numpy as np

from qec import codes, decoders, noise, pauli, stabilizer

bad = []


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'} | {name}" + (f" | {detail}" if detail else ""))
    if not ok:
        bad.append(name)


steane = codes.steane_code()
H = stabilizer.check_matrix(steane.stabilizers)
ALL = ["".join(t) for t in itertools.product("IXYZ", repeat=7)]


def products(gens):
    out = set()
    for mask in itertools.product((0, 1), repeat=len(gens)):
        cur = "I" * len(gens[0])
        for use, g in zip(mask, gens):
            if use:
                cur = pauli.pauli_multiply(cur, g)[1]
        out.add(cur)
    return sorted(out)


S = products(steane.stabilizers)
LOGICALS = {"I": "IIIIIII", "X": "XXXXXXX", "Y": "YYYYYYY", "Z": "ZZZZZZZ"}
h = np.array([[0, 0, 0, 1, 1, 1, 1], [0, 1, 1, 0, 0, 1, 1], [1, 0, 1, 0, 1, 0, 1]], dtype=np.uint8)
col = {tuple(int(t) for t in h[:, j]): j for j in range(7)}


def weight(label):
    return sum(c != "I" for c in label)


def separate_correction(syn):
    sx, sz = syn[:3], syn[3:]                  # X-check half first, as in the repository
    x, z = [0] * 7, [0] * 7
    if any(sz):
        x[col[tuple(sz)]] = 1                  # Z checks see bit flips: correct with X
    if any(sx):
        z[col[tuple(sx)]] = 1
    return pauli.xz_to_label(x, z)


def coset(C):
    return [pauli.pauli_multiply(C, s)[1] for s in S]


def enumerator(C):
    return tuple(Counter(weight(e) for e in coset(C)).get(w, 0) for w in range(8))


def same_class(A, B):
    return stabilizer.in_group(H, pauli.pauli_multiply(A, B)[1])


check("setup: |S| = 64, all 64 syndromes occur", len(S) == 64 and len({steane.syndrome_of(e) for e in ALL}) == 64)

# --- the headline numbers -------------------------------------------------------------------------------------------
syn_of = {e: steane.syndrome_of(e) for e in ALL}
sep_corr = {s: separate_correction(s) for s in set(syn_of.values())}
check("separate corrections have the right syndromes", all(steane.syndrome_of(c) == s for s, c in sep_corr.items()))
joint_fail = {e: steane.is_logical_error(e) for e in ALL}
sep_fail = {e: not same_class(e, sep_corr[syn_of[e]]) for e in ALL}
jc = [sum(joint_fail[e] for e in ALL if weight(e) == w) for w in range(8)]
sc = [sum(sep_fail[e] for e in ALL if weight(e) == w) for w in range(8)]
xp, zp = decoders.code_problems(steane)
lib = decoders.pauli_failing_counts(xp, zp, decoders.LookupDecoder(xp), decoders.LookupDecoder(zp))
check("joint and separate failing counts by weight: both 0,0,147,693,2226,3822,3675,1725 (total 12,288)",
      jc == sc == lib == [0, 0, 147, 693, 2226, 3822, 3675, 1725] and sum(jc) == 12_288, f"{jc}")
both = sum(joint_fail[e] and sep_fail[e] for e in ALL)
only_j = sum(joint_fail[e] and not sep_fail[e] for e in ALL)
only_s = sum(sep_fail[e] and not joint_fail[e] for e in ALL)
check("the decoders disagree on 3,584 errors: 1,792 fail only under joint, 1,792 only under separate; 10,496 fail under both",
      (both, only_j, only_s) == (10_496, 1_792, 1_792), f"{both}, {only_j}, {only_s}")
check("no quantity computed here equals 11,638 (the number quoted in the request does not appear in the data)",
      11_638 not in (both, only_j, only_s, sum(jc), 16_384 - sum(jc), both + only_j + only_s, only_j + only_s))

# --- per-syndrome comparison -----------------------------------------------------------------------------------------
diff = [s for s in sorted(sep_corr) if not same_class(steane.correction_for(s), sep_corr[s])]
check("the two decoders choose different logical classes in 28 of the 64 syndromes", len(diff) == 28, str(len(diff)))
check("all 28 have both syndrome halves non-zero and different (the 'mixed' syndromes of Chapter 13 §D.5)",
      all(any(s[:3]) and any(s[3:]) and s[:3] != s[3:] for s in diff))
mixed = [s for s in sep_corr if any(s[:3]) and any(s[3:]) and s[:3] != s[3:]]
check("there are 42 mixed syndromes; the decoders agree on 14 of them", len(mixed) == 42 and len(mixed) - len(diff) == 14)
check("KEY: in all 28 differing syndromes the two chosen cosets have identical weight enumerators",
      all(enumerator(steane.correction_for(s)) == enumerator(sep_corr[s]) for s in diff))
# Consequence written out: succeeding errors by weight are equal, syndrome by syndrome
ok = True
for s in diff:
    ok &= sorted(weight(e) for e in coset(steane.correction_for(s))) == sorted(weight(e) for e in coset(sep_corr[s]))
check("hence, syndrome by syndrome, both decoders save the same number of errors of each weight", ok)

# --- how many classes tie, and are both decoders most-likely-class decoders? -----------------------------------------
tie_sizes = Counter()
for s in mixed:
    c = steane.correction_for(s)
    enums = [enumerator(pauli.pauli_multiply(c, L)[1]) for L in LOGICALS.values()]
    tie_sizes[sorted(Counter(enums).values(), reverse=True)[0]] += 1
check("in each of the 42 mixed syndromes, three of the four logical classes have the same weight enumerator",
      tie_sizes == {3: 42}, str(dict(tie_sizes)))
example = diff[0]
cj = steane.correction_for(example)
ens = {k: enumerator(pauli.pauli_multiply(cj, L)[1]) for k, L in LOGICALS.items()}
print("     example syndrome", example, "joint", cj, "separate", sep_corr[example])
for k, e in ens.items():
    print(f"       class {k}-shifted coset: counts by weight 0..7 = {e}")


def coset_prob(C, p):
    q = p / 3
    return sum(q ** weight(e) * (1 - p) ** (7 - weight(e)) for e in coset(C))


for p in (0.001, 0.01, 0.05, 0.1, 0.2):
    ok_j = ok_s = True
    for s in sep_corr:
        c = steane.correction_for(s)
        probs = [coset_prob(pauli.pauli_multiply(c, L)[1], p) for L in LOGICALS.values()]
        top = max(probs)
        ok_j &= coset_prob(c, p) >= top * (1 - 1e-12)
        ok_s &= coset_prob(sep_corr[s], p) >= top * (1 - 1e-12)
    check(f"p = {p}: both decoders pick a most-likely logical class in every syndrome (depolarizing)", ok_j and ok_s)
exact = steane.exact_logical_error_rate(noise.depolarizing(0.1))
check("so both equal the optimal (degenerate maximum-likelihood) failure rate here; e.g. P_L(0.1) = 0.11542",
      abs(exact - 0.11542) < 1e-5)

# --- a noise model that is NOT a function of weight alone: the tie can break ------------------------------------------
biased = {"I": 0.9, "X": 0.08, "Y": 0.01, "Z": 0.01}
pj = sum(np.prod([biased[c] for c in e]) for e in ALL if joint_fail[e])
ps = sum(np.prod([biased[c] for c in e]) for e in ALL if sep_fail[e])
print(f"     biased channel {biased}: joint P_L = {pj:.6f}, separate P_L = {ps:.6f}")
check("under a biased channel (X 0.08, Y 0.01, Z 0.01) the two decoders' exact rates differ", abs(pj - ps) > 1e-6)
check("library exact rate under the biased channel equals the joint enumeration",
      abs(steane.exact_logical_error_rate(biased) - pj) < 1e-12)

print()
print("FAILED:" if bad else "All checks passed.", *bad, sep="\n  " if bad else "")
sys.exit(1 if bad else 0)
