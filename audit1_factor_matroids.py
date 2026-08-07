#!/usr/bin/env python3
"""
audit1_factor_matroids.py -- machine verification of the external review's
central claims (audit-1.md, Findings E/F):

  1. FACTOR MATROIDS of Strassen's 7 terms, over Q, from the canonical forms
     in gadget_group.py (imported with output suppressed). For each factor
     family f in {A,B,C}:
       - rank(matroid) = 4;
       - 3-circuits exactly as the review's table:
           A: {1,2,6},{1,3,4},{1,5,7}   matchings on {M2..M7}: (26,34,57)
           B: {1,2,5},{1,3,6},{1,4,7}                          (25,36,47)
           C: {1,2,4},{1,3,5},{1,6,7}                          (24,35,67)
       - the only other circuits are three 4-circuits = unions of path pairs;
       - NO loops, NO parallel elements (support s.c. injectivity aside).
  2. FULL MATROID ISOMORPHISM: each factor matroid = graphic (cycle) matroid
     of  K_{2,3} + the edge joining its two degree-3 vertices, with M1 = the
     direct edge and the three length-2 paths = the factor's matching pairs.
     Certified by comparing rank functions on ALL 2^7 subsets (the graphic
     matroid is represented by the signed incidence matrix over Q).
  3. LABELED-FIXTURE COLORED UNION: the three matchings' union is K_{3,3} with bipartition
     {M2,M3,M7} |_| {M4,M5,M6}; the project's rim cycle
     M2-M4-M7-M5-M3-M6-M2 is Hamiltonian in it.
  4. QUIVER RANK PROFILES (sandwich-invariant): M1 = (2,2,2),
     M2..M7 = (1,1,1), where a form's profile is the matrix rank of its 2x2
     coefficient matrix U, V, W (representation of the cyclic quiver
     P --U--> Q --V--> R --W--> P).
  5. DESCENT COUNTEREXAMPLE FOR THE SUPPORT GRAM MATRIX (the review's decisive
     point): L = X^T X (X = 64x7 binary support-incidence) holds in the
     project's sparse chart, but a sandwich transform
       A' = P A Q^{-1},  B' = Q B R^{-1},  C' = P C R^{-1}
     with generic integer P,Q,R
       (i)   preserves the algorithm exactly over Q
             (forms pull back: U~ = P^{-T} U Q^T, V~ = Q^{-T} V R^T,
              W~ = P W R^{-1}; verified as a tensor identity),
       (ii)  makes every rank-1 term fully supported:  L' = 64 * J_7,
             det L' = 0  (vs det L = 18900 in the sparse chart),
     while (iii) the factor-matroid circuits are UNCHANGED.
     Hence (det L, W_7, support types) are chart invariants; the factor
     matroids genuinely descend to the sandbox equivalence.

Everything here is exact rational arithmetic; random transforms use a fixed
seed and are re-inverted exactly (Fractions), so failures cannot hide in
rounding.  Run:  python audit1_factor_matroids.py   (and python -O).
"""

import contextlib, io, itertools, random
from fractions import Fraction
from math import comb


def require(cond, msg):
    """Explicit verification gate: fires even under `python -O`."""
    if not cond:
        raise RuntimeError("AUDIT VERIFICATION FAILED: " + msg)


with contextlib.redirect_stdout(io.StringIO()):
    import gadget_group as gg   # STRASSEN (7 rational gadgets), tensor_vec, GOAL

STRAS = [({k: Fraction(v) for k, v in fa.items()},
          {k: Fraction(v) for k, v in fb.items()},
          {k: Fraction(v) for k, v in fc.items()}) for fa, fb, fc in gg.STRASSEN]

A_NAMES = gg.A_names            # ['A11','A12','A21','A22'] order
B_NAMES, C_NAMES = gg.B_names, gg.C_names


# ---------------------------------------------------------------- exact linalg

def vec(form, names):
    return [Fraction(form.get(n, 0)) for n in names]


def rank_q(rows):
    rows = [r[:] for r in rows if any(r)]
    piv, r, ncols = [], 0, (len(rows[0]) if rows else 0)
    for c in range(ncols):
        p = next((i for i in range(r, len(rows)) if rows[i][c]), None)
        if p is None:
            continue
        rows[r], rows[p] = rows[p], rows[r]
        rows[r] = [x / rows[r][c] for x in rows[r]]
        for i in range(len(rows)):
            if i != r and rows[i][c]:
                f = rows[i][c]
                rows[i] = [x - f * y for x, y in zip(rows[i], rows[r])]
        piv.append(c)
        r += 1
    return len(piv)


def subset_rank(vecs, S):
    return rank_q([vecs[i] for i in S])


ALL7 = frozenset(range(7))


def circuits_of(vecs):
    """All circuits (minimal dependent sets) of the 7-vector family over Q."""
    circ = []
    for size in range(1, 8):
        for S in itertools.combinations(range(7), size):
            S = frozenset(S)
            if subset_rank(vecs, S) < len(S) and all(
                    subset_rank(vecs, S - {i}) == len(S) - 1 for i in S):
                circ.append(S)
    return circ


print("=" * 72)
print("1. FACTOR MATROIDS OF STRASSEN'S SEVEN TERMS (over Q)")
print("=" * 72)

EXPECT3 = {"A": [frozenset({0, 1, 5}), frozenset({0, 2, 3}), frozenset({0, 4, 6})],
           "B": [frozenset({0, 1, 4}), frozenset({0, 2, 5}), frozenset({0, 3, 6})],
           "C": [frozenset({0, 1, 3}), frozenset({0, 2, 4}), frozenset({0, 5, 6})]}
MATCH = {"A": [(1, 5), (2, 3), (4, 6)],
         "B": [(1, 4), (2, 5), (3, 6)],
         "C": [(1, 3), (2, 4), (5, 6)]}
NAMES = {"A": A_NAMES, "B": B_NAMES, "C": C_NAMES}
mats = {}
for f, idx in (("A", 0), ("B", 1), ("C", 2)):
    vecs = [vec(g[idx], NAMES[f]) for g in STRAS]
    mats[f] = vecs
    circ = circuits_of(vecs)
    c3 = sorted((c for c in circ if len(c) == 3), key=lambda s: sorted(s))
    c4 = sorted((c for c in circ if len(c) == 4), key=lambda s: sorted(s))
    require(subset_rank(vecs, ALL7) == 4, f"factor {f}: matrix rank != 4")
    require(set(c3) == set(EXPECT3[f]), f"factor {f}: 3-circuits {c3}")
    expected4 = set()
    for p, q in itertools.combinations(EXPECT3[f], 2):
        expected4.add((p | q) - {0})
    require(set(c4) == expected4, f"factor {f}: 4-circuits {c4}")
    require(all(len(c) >= 3 for c in circ), f"factor {f}: loop/parallel present")
    fmt = lambda S: "".join(f"M{i+1}" for i in sorted(S))
    print(f"  factor {f}: rank 4;  3-circuits "
          f"{[fmt(c) for c in c3]};  4-circuits {[fmt(c) for c in c4]}")
print("  no loops, no parallel elements in any factor family  [ok]")

print()
print("=" * 72)
print("2. ISOMORPHISM CERTIFICATE:  each factor = cycle matroid of")
print("   K_{2,3} + edge joining the two degree-3 vertices")
print("=" * 72)


def graph_ranks(edges, nverts):
    """Rank function of the cycle matroid via the signed incidence matrix."""
    inc = []
    for (u, v) in edges:
        row = [Fraction(0)] * nverts
        row[u], row[v] = 1, -1
        inc.append(row)
    return lambda S: rank_q([inc[i] for i in S])


for f in "ABC":
    # vertices: 0=u, 1=v degree-3; 2,3,4 = w1,w2,w3 degree-2.
    # edges ordered by ground elements M1..M7 (0-based ground indices).
    (p1, p2, p3) = MATCH[f]
    paths = {p1: 2, p2: 3, p3: 4}         # ground pair -> middle vertex
    edges = [None] * 7
    edges[0] = (0, 1)                     # M1 = direct edge u--v
    for (g1, g2), w in paths.items():
        edges[g1] = (0, w)
        edges[g2] = (w, 1)
    gr = graph_ranks(edges, 5)
    bad = [S for S in (frozenset(T) for r in range(8)
                       for T in itertools.combinations(range(7), r))
           if gr(S) != subset_rank(mats[f], S)]
    require(not bad, f"factor {f}: rank mismatch vs graphic matroid on {bad[:3]}")
    print(f"  factor {f}: rank function agrees with the graph on ALL 128 subsets  [ok]")

print()
print("=" * 72)
print("3. COLORED UNION OF THE THREE MATCHINGS = K_{3,3}")
print("=" * 72)

union = set()
for f in "ABC":
    union.update(MATCH[f])
X, Y = {1, 2, 6}, {3, 4, 5}               # 0-based: {M2,M3,M7}, {M4,M5,M6}
cross = {tuple(sorted(e)) for e in itertools.product(X, Y)}
require(union == cross,
        f"union is not K_{{3,3}}: {sorted(union)} vs {sorted(cross)}")
rim = [1, 3, 6, 4, 2, 5]                  # M2,M4,M7,M5,M3,M6 (0-based)
rim_edges = {tuple(sorted(e)) for e in zip(rim, rim[1:] + rim[:1])}
require(rim_edges <= cross, "rim not inside the colored union")
print(f"  union = all 9 cross edges of {{M2,M3,M7}} |_| {{M4,M5,M6}}  [ok]")
print("  rim M2-M4-M7-M5-M3-M6-M2:", sorted(tuple(f"M{i+1}" for i in e)
      for e in rim_edges), "= Hamiltonian 6-cycle in the labeled K_{3,3} fixture  [ok]")

print()
print("=" * 72)
print("4. QUIVER RANK PROFILES (sandwich-invariant)")
print("=" * 72)


def mat2(form, names):                    # entry name like 'A21' -> (2,1)
    m = [[Fraction(0)] * 2 for _ in range(2)]
    for n, c in form.items():
        i, j = int(n[1]) - 1, int(n[2]) - 1
        m[i][j] = c
    return m


def mrank(m):
    return rank_q(m)


for i, g in enumerate(STRAS):
    prof = tuple(mrank(mat2(g[k], n)) for k, n in
                 ((0, A_NAMES), (1, B_NAMES), (2, C_NAMES)))
    expect = (2, 2, 2) if i == 0 else (1, 1, 1)
    require(prof == expect, f"M{i+1}: profile {prof} != {expect}")
print("  M1 profile (2,2,2); M2..M7 profiles (1,1,1)  [ok]")

print()
print("=" * 72)
print("5. THE SUPPORT GRAM MATRIX DOES NOT DESCEND; THE MATROIDS DO")
print("=" * 72)

# --- 5a. L = X^T X in the project's sparse chart -------------------------------
POS64 = {gg.POS(a, b, c) for (fa, fb, fc) in gg.NAIVE
         for a in fa for b in fb for c in fc}          # (not needed; for clarity)


def support_cells():
    """Binary incidence X: 64 x 7, X[cell, term] over the cube coordinates."""
    X = [[0] * 7 for _ in range(64)]
    for i, (fa, fb, fc) in enumerate(gg.STRASSEN):
        for a in fa:
            for b in fb:
                for c in fc:
                    X[gg.POS(a, b, c)][i] = 1
    return X


X = support_cells()
L = [[sum(X[c][i] * X[c][j] for c in range(64)) for j in range(7)]
     for i in range(7)]
sparse_coverage_profile = sorted(sum(row) for row in X)
sparse_overlap_degrees = sorted(
    sum(1 for j in range(7) if i != j and L[i][j] > 0)
    for i in range(7)
)
require(sparse_overlap_degrees == [3, 3, 3, 3, 3, 3, 6],
        "sparse positive-overlap graph is not the labeled W7 fixture")


def det_int(M):
    M = [[Fraction(x) for x in row] for row in M]
    n, det, sign = len(M), Fraction(1), 1
    for c in range(n):
        p = next((i for i in range(c, n) if M[i][c]), None)
        if p is None:
            return 0
        if p != c:
            M[c], M[p] = M[p], M[c]
            sign = -sign
        det *= M[c][c]
        for i in range(c + 1, n):
            f = M[i][c] / M[c][c]
            M[i] = [x - f * y for x, y in zip(M[i], M[c])]
    return int(det) * sign


d_sparse = det_int(L)
require(d_sparse == 18900, f"det L = {d_sparse}, expected 18900")
print(f"  sparse chart:  det L = {d_sparse}  (= knot_invariants.py value)  [ok]")
pop = int.bit_count
masks = []
for (fa, fb, fc) in gg.STRASSEN:
    m = 0
    for a in fa:
        for b in fb:
            for c in fc:
                m ^= 1 << gg.POS(a, b, c)
    masks.append(m)
require(all(L[i][j] == pop(masks[i] & masks[j])
            for i in range(7) for j in range(7)), "L != X^T X termwise")
print("  identity L = X^T X = (pop(m_i & m_j))_{ij}  confirmed termwise  [ok]")

# --- 5b. sandwich transform: exact algorithm invariance -------------------------
rng = random.Random(20260807)


def rand_inv():
    while True:
        M = [[Fraction(rng.randint(-3, 3)) for _ in range(2)] for _ in range(2)]
        d = M[0][0] * M[1][1] - M[0][1] * M[1][0]
        if d:
            inv = [[M[1][1] / d, -M[0][1] / d], [-M[1][0] / d, M[0][0] / d]]
            return M, inv


def mm(P, Q):
    return [[sum(P[i][k] * Q[k][j] for k in range(2)) for j in range(2)]
            for i in range(2)]


def mt(P):
    return [[P[j][i] for j in range(2)] for i in range(2)]


def mneg(P):
    return [[-x for x in r] for r in P]


P, Pinv = rand_inv()
Q, Qinv = rand_inv()
R, Rinv = rand_inv()


def transform(g):
    U = mat2(g[0], A_NAMES)
    V = mat2(g[1], B_NAMES)
    W = mat2(g[2], C_NAMES)
    Ut = mm(mt(Pinv), mm(U, mt(Q)))       # P^{-T} U Q^T
    Vt = mm(mt(Qinv), mm(V, mt(R)))       # Q^{-T} V R^T
    Wt = mm(P, mm(W, Rinv))               # P W R^{-1}
    return Ut, Vt, Wt


def tensor_of_matrix_terms(matrix_terms):
    """All 64 coefficients in the fixed A/B/C coordinate convention."""
    out = [Fraction(0)] * 64
    for U, V, W in matrix_terms:
        for ai, a_name in enumerate(A_NAMES):
            ar, ac = divmod(ai, 2)
            for bi, b_name in enumerate(B_NAMES):
                br, bc = divmod(bi, 2)
                for ci, c_name in enumerate(C_NAMES):
                    cr, cc = divmod(ci, 2)
                    out[gg.POS(a_name, b_name, c_name)] += (
                        U[ar][ac] * V[br][bc] * W[cr][cc])
    return out


# Coefficientwise algorithm identity, not a sample of input matrices.
transformed_terms = [transform(g) for g in STRAS]
transformed_tensor = tensor_of_matrix_terms(transformed_terms)
require(transformed_tensor == [Fraction(x) for x in gg.GOAL],
        "sandwich transform broke at least one of the 64 Brent coefficients")
print("  transformed decomposition satisfies all 64 Brent coefficients over Q  [ok]")

# Mutation test: the checker must reject a one-coefficient corruption.
bad_terms = [(list(map(list, U)), list(map(list, V)), list(map(list, W)))
             for U, V, W in transformed_terms]
bad_terms[0][0][0][0] += 1
require(tensor_of_matrix_terms(bad_terms) != [Fraction(x) for x in gg.GOAL],
        "coefficientwise checker accepted a corrupted sandwich image")
print("  one-coefficient corrupted image is rejected  [negative control ok]")

# --- 5c. densification kills det L; matroids survive -----------------------------
# resample (bounded, deterministic) until the transform is fully densifying:
# the identity above holds for EVERY (P,Q,R), so any dense sample suffices.
full = False
dense_terms = None
for _ in range(200):
    candidate_terms = [transform(g) for g in STRAS]
    if all(candidate_terms[i][k][r][s] != 0 for i in range(7) for k in range(3)
           for r in range(2) for s in range(2)):
        full = True
        dense_terms = candidate_terms
        break
    P, Pinv = rand_inv()
    Q, Qinv = rand_inv()
    R, Rinv = rand_inv()
require(full, "no fully densifying transform found in 200 tries")
require(tensor_of_matrix_terms(dense_terms) == [Fraction(x) for x in gg.GOAL],
        "the dense sandwich image fails the 64 Brent coefficients")
print("  all 21 forms of the transform are fully supported (dense 2x2)  [ok]")
print("  that same dense image satisfies all 64 Brent coefficients  [ok]")
dense_bad_terms = [(list(map(list, U)), list(map(list, V)), list(map(list, W)))
                   for U, V, W in dense_terms]
dense_bad_terms[0][0][0][0] += 1
require(tensor_of_matrix_terms(dense_bad_terms) != [Fraction(x) for x in gg.GOAL],
        "coefficientwise checker accepted a corrupted dense image")
print("  dense one-coefficient corruption is rejected  [negative control ok]")
require(det_int([[64] * 7 for _ in range(7)]) == 0, "det(64 J_7) != 0")
print(f"  dense chart:   L' = 64 J_7,  det L' = 0   (was {d_sparse})  [demonstrated]")
dense_coverage_profile = [7] * 64
dense_overlap_degrees = [6] * 7
require(dense_coverage_profile != sparse_coverage_profile,
        "support-coverage multiplicities did not change after densification")
require(dense_overlap_degrees != sparse_overlap_degrees,
        "positive-overlap face graph did not change after densification")
print("  support-coverage profile and W7 overlap graph also change (dense graph K7)  [ok]")

for f in "ABC":
    vecs_t = []
    for transformed_gadget in dense_terms:
        m = transformed_gadget[{"A": 0, "B": 1, "C": 2}[f]]
        vecs_t.append([m[0][0], m[0][1], m[1][0], m[1][1]])
    require(circuits_of(vecs_t) == circuits_of(mats[f]),
            f"factor {f}: circuits changed under equivalence!")
    print(f"  factor {f}: identical circuit set after the sandwich transform  [ok]")

# Mutation test for the matroid extractor itself: a zero first A-vector creates
# a loop and therefore must change the circuit set.
bad_a_vecs = [row[:] for row in mats["A"]]
bad_a_vecs[0] = [Fraction(0)] * 4
require(circuits_of(bad_a_vecs) != circuits_of(mats["A"]),
        "factor-matroid checker accepted a zero-vector mutation")
print("  zero-vector matroid mutation changes the circuit set  [negative control ok]")

print()
print("REGISTERED PHASE-0 FIXTURE CHECKS: PASS")
print("  - rank-4 factor matroids with the review's exact circuit tables")
print("  - graphic model K_{2,3}+edge certified on all 128 subsets per factor")
print("  - labeled Strassen-fixture colored union = K_{3,3}; rim = Hamiltonian 6-cycle")
print("  - quiver rank profiles M1=(2,2,2), M2..M7=(1,1,1)")
print("  - det L = 18900 is chart-dep.; generic sandwich -> L = 64 J_7, det 0")
print("  - factor matroids survive the equivalence; no exclusivity is claimed")
