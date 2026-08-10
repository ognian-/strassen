"""Grounding computations for the theory-3 extension (incidence geometry,
automation, inverse-representation bridges).  Deterministic; prints only.

1. Box-meet table of the leaders' seven boxes: the overlap graph W_7 derived
   from the meet semilattice (theory-2 S3), omega values and leg shapes, and
   the stronger goal-cube quotient / closed-star identification.
2. Slice-capacitated edge cover on the meet graph: min-cover value = 6 = beta,
   exact-cover count = 2 = #minimizers, and the circulation orientations.
3. The two sign minimizers ARE the two rim-cycle orientations.
4. Smith normal form + prime ranks of the unsigned 0/1 lift of the 20x36
   GF(2) sign matrix, kept distinct from the oriented magnitude matrix.
5. Atom-orbit collapse of the S5.2 census (G16 strata) + hinge coverage:
   weight-4 shifts sit inside the two-atom census; classification is constant
   on G16 atom orbits.
6. The 17-dimensional leader sign kernel splits as 14 term-gauge directions
   plus three relative diagonal-sandwich directions; only eight occurrence
   signings remain after gauge.
7. The unsigned 0/1 lift of the sign matrix and the oriented magnitude matrix
   have different Smith behavior on the shifted-word census.
8. The order-48 chart group acts faithfully as Aut(Q3) on goal monomials; its
   central inversion is the kernel on the four body diagonals.
"""
import itertools, time
from collections import Counter, defaultdict
from gadget_universe import build_universe, load_syzygies
from gadget_isotropy import get_u2_isotropy
from theory2_exact import _chart_action, _strassen_key_rows, _gadget_keys

t0 = time.time()
gadgets, masks, goal_mask, naive_idx, *_ = build_universe(2, cap=2)
keys = _gadget_keys(gadgets, 2)
key_to_index = {k: i for i, k in enumerate(keys)}
base_leader = tuple(sorted(key_to_index[r] for r in _strassen_key_rows()))
g16 = get_u2_isotropy().gadget_permutations
leaders = tuple(sorted({tuple(sorted(p[i] for i in base_leader)) for p in g16}))
assert len(leaders) == 4

N2 = 4
GOAL_CELLS = set()
mm = goal_mask
while mm:
    b = mm & -mm; GOAL_CELLS.add(b.bit_length() - 1); mm ^= b

def cells_of(g):
    m = masks[g]; out = set()
    while m:
        b = m & -m; out.add(b.bit_length() - 1); m ^= b
    return out

def cell_to_abc(p):
    ic = p % N2; ib = (p // N2) % N2; ia = p // (N2 * N2)
    return ((ia // 2, ia % 2), (ib // 2, ib % 2), (ic // 2, ic % 2))

# ---- sign system (copied from sign_budget.py to avoid import-time runs)
def gf2_solve(rows, rhs, nv):
    rows = rows[:]; rhs = rhs[:]
    pivots = {}; r = 0
    for c in range(nv):
        k = next((k for k in range(r, len(rows)) if (rows[k] >> c) & 1), None)
        if k is None: continue
        rows[r], rows[k] = rows[k], rows[r]; rhs[r], rhs[k] = rhs[k], rhs[r]
        for k2 in range(len(rows)):
            if k2 != r and (rows[k2] >> c) & 1:
                rows[k2] ^= rows[r]; rhs[k2] ^= rhs[r]
        pivots[c] = r; r += 1
    for k in range(r, len(rows)):
        if rhs[k] & 1: return (False, r, None, None, None, None)
    part = 0
    for c, rr in pivots.items():
        if rhs[rr] & 1: part |= (1 << c)
    free = [c for c in range(nv) if c not in pivots]
    ker = []
    for f in free:
        v = 1 << f
        for c, rr in pivots.items():
            if (rows[rr] >> f) & 1: v |= (1 << c)
        ker.append(v)
    return (True, r, len(free), part, ker, pivots)

def sign_system(word):
    word = tuple(sorted(word))
    cov = defaultdict(list)
    for g in word:
        for p in cells_of(g): cov[p].append(g)
    if any((p in GOAL_CELLS and len(v) != 1) or (p not in GOAL_CELLS and len(v) != 2)
           for p, v in cov.items()):
        return (False, {"reason": "not-clean"})
    vid = {}; rows = []; rhs = []
    for p, v in cov.items():
        a, b, c = cell_to_abc(p)
        bits = 0
        for g in v:
            for leg, e in ((0, a), (1, b), (2, c)):
                key = (g, leg, e)
                if key not in vid: vid[key] = len(vid)
                bits |= 1 << vid[key]
        rows.append(bits); rhs.append(0 if p in GOAL_CELLS else 1)
    ok, rank, kdim, part, ker, piv = gf2_solve(rows, rhs, len(vid))
    return (True, {"nv": len(vid), "rank": rank, "kdim": kdim,
                   "part": part, "ker": ker, "vid": dict(vid),
                   "rowcells": list(cov.items())})

L = leaders[0]
inc = {g: bin(masks[g] & goal_mask).count("1") for g in L}
hub = next(g for g in L if inc[g] == 2)
rim = [g for g in L if g != hub]
boxes = {g: cells_of(g) for g in L}
legs = {g: tuple(set(l) for l in gadgets[g]) for g in L}

# ---------------------------------------------------------------- 1. meets
print("=" * 70)
print("1. BOX-MEET TABLE (leader 0): overlap graph derived from meets")
print("=" * 70)
meet_rows = []
for g, h in itertools.combinations(L, 2):
    meet = boxes[g] & boxes[h]
    if not meet: continue
    lm = tuple(len(legs[g][k] & legs[h][k]) for k in range(3))
    assert lm[0] * lm[1] * lm[2] == len(meet)
    kinds = "".join("G" if p in GOAL_CELLS else "J" for p in sorted(meet))
    meet_rows.append((g, h, len(meet), lm, sorted(meet), kinds))
print(f"{len(meet_rows)} non-empty pairwise meets; omega histogram:",
      dict(Counter(r[2] for r in meet_rows)))
print("meets containing a GOAL cell:", sum(1 for r in meet_rows if "G" in r[5]))
all_meets_ident = []
for Li in leaders:
    hi = next(g for g in Li if bin(masks[g] & goal_mask).count("1") == 2)
    tab = []
    for g, h in itertools.combinations(Li, 2):
        meet = cells_of(g) & cells_of(h)
        tab.append((len(meet), hi in (g, h)))
    all_meets_ident.append(Counter(tab))
print("all four leaders identical meet table:", len(set(tuple(sorted(c.items())) for c in all_meets_ident)) == 1)

adj = defaultdict(set)
for g, h, w, lm, cells, kinds in meet_rows:
    adj[g].add(h); adj[h].add(g)
print("degrees:", sorted(len(adj[g]) for g in L), "; hub is the degree-6 vertex:",
      len(adj[hub]) == 6)
rim_adj = {g: sorted(adj[g] - {hub}) for g in rim}
# rim cycle order
print("rim degrees inside rim:", dict(Counter(len(v) for v in rim_adj.values())))
order = [rim[0]]
prev, cur = None, rim[0]
while len(order) < 6:
    a, b = rim_adj[cur]
    nxt = b if a == prev else a
    order.append(nxt); prev, cur = cur, nxt
print("rim 6-cycle order:", order, "; closes:", order[0] in rim_adj[order[-1]],
      "distinct:", len(set(order)) == 6)
hub_meet_cell = {}
for g in rim:
    m = boxes[hub] & boxes[g]
    assert len(m) == 1
    hub_meet_cell[g] = next(iter(m))
print("hub-meet cells distinct per rim gadget:", len(set(hub_meet_cell.values())) == 6)
rim_meet_cell = defaultdict(dict)
for i in range(6):
    g, h = order[i], order[(i + 1) % 6]
    m = boxes[g] & boxes[h]
    assert len(m) == 1
    rim_meet_cell[g][h] = next(iter(m))
    rim_meet_cell[h][g] = next(iter(m))

# The stronger model: goal cells are Q3 vertices and junk cells are Q3 edges;
# each gadget box is the closed star of its goal vertex (the seed is the union
# of the two antipodal closed stars).
def goal_vertex(p):
    a, b, c = cell_to_abc(p)
    i, j = a; j2, k = b; i2, k2 = c
    assert j == j2 and i == i2 and k == k2
    return (i, j, k)

cube_vertices = tuple(itertools.product(range(2), repeat=3))
cube_edges = {
    frozenset((left, right))
    for left, right in itertools.combinations(cube_vertices, 2)
    if sum(a != b for a, b in zip(left, right)) == 1
}
cube_models_ok = []
for Li in leaders:
    goals_by_gadget = {
        g: {goal_vertex(p) for p in cells_of(g) & GOAL_CELLS} for g in Li
    }
    seed = next(g for g in Li if len(goals_by_gadget[g]) == 2)
    assert all(len(goals_by_gadget[g]) == (2 if g == seed else 1) for g in Li)
    seed_goals = tuple(sorted(goals_by_gadget[seed]))
    assert seed_goals[1] == tuple(1 - x for x in seed_goals[0])
    junk_to_edge = {}
    for p in set().union(*(cells_of(g) for g in Li)) - GOAL_CELLS:
        covering = [g for g in Li if p in cells_of(g)]
        assert len(covering) == 2
        endpoints = []
        for g in covering:
            if g != seed:
                endpoints.append(next(iter(goals_by_gadget[g])))
        if seed in covering:
            rim_vertex = endpoints[0]
            candidates = [
                vertex for vertex in goals_by_gadget[seed]
                if sum(a != b for a, b in zip(vertex, rim_vertex)) == 1
            ]
            assert len(candidates) == 1
            endpoints.append(candidates[0])
        edge = frozenset(endpoints)
        assert len(edge) == 2 and edge in cube_edges
        junk_to_edge[p] = edge
    assert set(junk_to_edge.values()) == cube_edges and len(junk_to_edge) == 12
    for g in Li:
        actual = {junk_to_edge[p] for p in cells_of(g) - GOAL_CELLS}
        expected = {
            edge for edge in cube_edges
            if any(vertex in edge for vertex in goals_by_gadget[g])
        }
        assert actual == expected
    cube_models_ok.append(True)
print("goal-cube quotient / closed-star model on all four leaders:",
      all(cube_models_ok))

# ------------------------------------------------- 2. covering enumeration
print()
print("=" * 70)
print("2. PIN-FREE SLICE CAPACITIES AND EXACT EDGE COVERS")
print("=" * 70)
def pin_free_slices(g):
    """list of (leg k, entry e, junk-mass, frozenset junk cells) with junk>0."""
    out = []
    for k in range(3):
        dj = defaultdict(set); dg = defaultdict(set)
        for p in boxes[g]:
            a, b, c = cell_to_abc(p)
            e = (a, b, c)[k]
            (dg if p in GOAL_CELLS else dj)[e].add(p)
        for e, js in dj.items():
            if not dg.get(e) and js:
                out.append((k, e, len(js), frozenset(js)))
    return out

pf = {g: pin_free_slices(g) for g in L}
amort = {g: max((s[2] for s in pf[g]), default=0) for g in L}
print("pin-free slice junk masses per gadget:",
      {g: sorted(s[2] for s in pf[g]) for g in L})
hub_edge = {g: frozenset([hub_meet_cell[g]]) for g in rim}
for g in rim:
    lab = []
    for k, e, jm, js in pf[g]:
        kind = ("hub+" if hub_meet_cell[g] in js else "") + \
               f"{len(js - {hub_meet_cell[g]})}rim"
        lab.append(("ABC"[k], e, jm, kind))
    print(f"  rim {g}: pin-free slices {lab}")
edges = [frozenset((g, h)) for g, h, w, lm, c, k in meet_rows]
edge_cells = {frozenset((g, h)): set(c) for g, h, w, lm, c, k in meet_rows}
# exact covers: subset of pin-free slices, every meet edge covered exactly once
cell_edge = {}
for ed, cs in edge_cells.items():
    for p in cs:
        cell_edge[p] = ed
covers = []
choices = [[None] + pf[g] for g in order]
for combo in itertools.product(*choices):
    used = 0; covercount = Counter()
    for g, ch in zip(order, combo):
        if ch is None: continue
        used += 1
        for p in ch[3]:
            covercount[cell_edge[p]] += 1
    if len(covercount) == len(edges) and all(v == 1 for v in covercount.values()):
        covers.append((used, combo))
hcb = Counter(u for u, _ in covers)
print("exact edge covers by pin-free slices, by #slices used:", dict(hcb))
print("  -> min-slice cover value =", min(hcb), " with",
      hcb[min(hcb)], "covers  (compare beta=6, #minimizers=2)")
def orientation_of(combo):
    """For each rim gadget in cycle order: does its slice pay rim edge to
    successor (+) or predecessor (-)?"""
    out = []
    for i, g in enumerate(order):
        ch = combo[i]
        if ch is None: out.append("0"); continue
        cells = ch[3]
        p_s = rim_meet_cell[g][order[(i + 1) % 6]]
        prev_cell = rim_meet_cell[g][order[(i - 1) % 6]]
        if p_s in cells and prev_cell not in cells: out.append("+")
        elif prev_cell in cells and p_s not in cells: out.append("-")
        else: out.append("?")
    return "".join(out)
for u, combo in covers:
    print("   cover:", orientation_of(combo),
          [("ABC"[c[0]], c[1]) if c else None for c in combo])

# ------------------------------------------- 3. minimizers vs orientations
print()
print("=" * 70)
print("3. THE TWO SIGN MINIMIZERS AS THE TWO ORIENTATIONS")
print("=" * 70)
s = sign_system(L)[1]
part, ker, vid = s["part"], s["ker"], s["vid"]
inv = {i: k for k, i in vid.items()}
sol = []
for bits in range(1 << len(ker)):
    w = part; bk = bits
    while bk:
        b = (bk & -bk).bit_length() - 1; w ^= ker[b]; bk &= bk - 1
    sol.append(w)
best = min(bin(w).count("1") for w in sol)
mins = [w for w in sol if bin(w).count("1") == best]
def negs_of(w):
    out = defaultdict(list)
    for b in range(len(vid)):
        if (w >> b) & 1:
            g, leg, e = inv[b]
            out[g].append(("ABC"[leg], e))
    return out
def min_orientation(w):
    n = negs_of(w)
    out = []
    for i, g in enumerate(order):
        lst = n.get(g, [])
        if len(lst) != 1: return None
        leg, e = lst[0]
        k = "ABC".index(leg)
        cells = {p for p in boxes[g] if cell_to_abc(p)[k] == e}
        p_s = rim_meet_cell[g][order[(i + 1) % 6]]
        prev_cell = rim_meet_cell[g][order[(i - 1) % 6]]
        if p_s in cells and prev_cell not in cells: out.append("+")
        elif prev_cell in cells and p_s not in cells: out.append("-")
        else: out.append("?")
    return "".join(out)
for mi, w in enumerate(mins):
    print(f" minimizer {mi}: orientation {min_orientation(w)}, negatives "
          f"{ {g: sorted(v) for g, v in negs_of(w).items()} }")

# ----------------------------- 3b. occurrence quotient and symmetry kernel
print()
print("=" * 70)
print("3b. SIGN KERNEL = TERM GAUGES + DIAGONAL SANDWICH SIGNS")
print("=" * 70)

occurrences = []
occurrence_rows = []
for g in L:
    for p in sorted(boxes[g]):
        occurrences.append((g, p))
        row = 0
        for leg, e in enumerate(cell_to_abc(p)):
            row ^= 1 << vid[(g, leg, e)]
        occurrence_rows.append(row)

def bitrow_rank(rows):
    basis = {}
    for row in rows:
        value = row
        while value:
            pivot = value.bit_length() - 1
            if pivot in basis:
                value ^= basis[pivot]
            else:
                basis[pivot] = value
                break
    return len(basis)

# Each rank-one term has the familiar two-dimensional sign gauge: flip two
# whole factors.  These vectors kill every occurrence sign, not merely M.
term_gauges = []
for g in L:
    for left, right in ((0, 1), (0, 2)):
        value = 0
        for leg in (left, right):
            for e in gadgets[g][leg]:
                value ^= 1 << vid[(g, leg, e)]
        term_gauges.append(value)

# Signs of diagonal P,Q,R sandwich matrices.  In characteristic two the
# inverse signs equal the signs, so a P-coordinate flips A and C entries, a
# Q-coordinate flips A and B, and an R-coordinate flips B and C.
diagonal_signs = []
for family in range(3):
    for coordinate in range(2):
        value = 0
        for g in L:
            for leg, form in enumerate(gadgets[g]):
                for e in form:
                    i, j = e
                    hit = (
                        family == 0
                        and ((leg == 0 and i == coordinate)
                             or (leg == 2 and i == coordinate))
                    ) or (
                        family == 1
                        and ((leg == 0 and j == coordinate)
                             or (leg == 1 and i == coordinate))
                    ) or (
                        family == 2
                        and ((leg == 1 and j == coordinate)
                             or (leg == 2 and j == coordinate))
                    )
                    if hit:
                        value ^= 1 << vid[(g, leg, e)]
        diagonal_signs.append(value)

assert all(not ((row & gauge).bit_count() & 1)
           for row in occurrence_rows for gauge in term_gauges)
constraint_bitrows = []
for p, covering in s["rowcells"]:
    row = 0
    for g in covering:
        for leg, e in enumerate(cell_to_abc(p)):
            row ^= 1 << vid[(g, leg, e)]
    constraint_bitrows.append(row)
assert all(not ((row & direction).bit_count() & 1)
           for row in constraint_bitrows for direction in diagonal_signs)
assert bitrow_rank(term_gauges + diagonal_signs) == len(vid) - bitrow_rank(
    constraint_bitrows
)
print(" occurrence map rank/kernel:", bitrow_rank(occurrence_rows),
      len(vid) - bitrow_rank(occurrence_rows))
print(" term-gauge rank:", bitrow_rank(term_gauges),
      "; diagonal-sandwich rank:", bitrow_rank(diagonal_signs),
      "; combined rank:", bitrow_rank(term_gauges + diagonal_signs),
      "; diagonal quotient mod gauge:",
      bitrow_rank(term_gauges + diagonal_signs) - bitrow_rank(term_gauges))

# Quotient all 2^17 solutions by their induced occurrence signs.  The fibers
# must be the 2^14 term-gauge orbits.
occurrence_classes = defaultdict(Counter)
for signing in sol:
    occurrence_signing = 0
    for oi, row in enumerate(occurrence_rows):
        if (row & signing).bit_count() & 1:
            occurrence_signing |= 1 << oi
    occurrence_classes[occurrence_signing][signing.bit_count()] += 1
class_minima = Counter((min(hist), hist[min(hist)])
                       for hist in occurrence_classes.values())
print(" occurrence-signing classes:", len(occurrence_classes),
      "; fiber sizes:", Counter(sum(hist.values())
                                for hist in occurrence_classes.values()))
print(" (minimum entry weight, multiplicity inside gauge fiber):",
      dict(sorted(class_minima.items())))

curvature_codims = []
for g in L:
    a, b, c = map(len, gadgets[g])
    curvature_codims.append(a * b * c - (a + b + c - 2))
print(" local separability-curvature codimensions:", curvature_codims,
      "sum =", sum(curvature_codims))

# ------------------------------------------------- 4. SNF of sign matrix
print()
print("=" * 70)
print("4. SMITH DATA OF THE UNSIGNED 0/1 LIFT OF THE SIGN MATRIX")
print("=" * 70)
rows_m, oriented_rows_m, rhs_m = [], [], []
for p, v in s["rowcells"]:
    a, b, c = cell_to_abc(p)
    dense = [0] * 36
    oriented = [0] * 36
    for side, g in enumerate(v):
        for leg, e in ((0, a), (1, b), (2, c)):
            dense[vid[(g, leg, e)]] = 1
            oriented[vid[(g, leg, e)]] = 1 if side == 0 else -1
    rows_m.append(dense)
    oriented_rows_m.append(oriented)
    rhs_m.append(0 if p in GOAL_CELLS else 1)

def rank_modp(mat, p):
    A = [r[:] for r in mat]; nr, nc = len(A), len(A[0]); r = 0
    for c in range(nc):
        k0 = next((k for k in range(r, nr) if A[k][c] % p), None)
        if k0 is None: continue
        A[r], A[k0] = A[k0], A[r]
        iv = pow(A[r][c] % p, p - 2, p)
        A[r] = [(x * iv) % p for x in A[r]]
        for k2 in range(nr):
            if k2 != r and A[k2][c] % p:
                f = A[k2][c] % p
                A[k2] = [(x - f * y) % p for x, y in zip(A[k2], A[r])]
        r += 1
    return r

def snf(A0):
    A = [list(r) for r in A0]
    m, n = len(A), len(A[0])
    res, k = [], 0
    while k < m and k < n:
        pi = pj = None
        for i in range(k, m):
            for j in range(k, n):
                if A[i][j] and (pi is None or abs(A[i][j]) < abs(A[pi][pj])):
                    pi, pj = i, j
        if pi is None:
            break
        A[k], A[pi] = A[pi], A[k]
        for r in A: r[k], r[pj] = r[pj], r[k]
        while True:
            reduced = True
            for i in range(k + 1, m):
                if A[i][k]:
                    reduced = False
                    q = A[i][k] // A[k][k]
                    A[i] = [a - q * b for a, b in zip(A[i], A[k])]
                    if A[i][k]:
                        A[k], A[i] = A[i], A[k]
            for j in range(k + 1, n):
                if A[k][j]:
                    reduced = False
                    q = A[k][j] // A[k][k]
                    for r in A: r[j] -= q * r[k]
                    if A[k][j]:
                        for r in A: r[k], r[j] = r[j], r[k]
            if reduced:
                break
        bad = None
        for i in range(k + 1, m):
            for j in range(k + 1, n):
                if A[i][j] % A[k][k]:
                    bad = i; break
            if bad is not None: break
        if bad is None:
            res.append(abs(A[k][k])); k += 1
        else:
            for j in range(n):
                A[k][j] += A[bad][j]
    return res

# self-test tiny SNFs against the determinantal-divisor definition
import random
def gcd_minors(A, k):
    from math import gcd
    g = 0
    for rows in itertools.combinations(range(len(A)), k):
        for cols in itertools.combinations(range(len(A[0])), k):
            sub = [[A[i][j] for j in cols] for i in rows]
            d = round(abs(det_int(sub)))
            g = gcd(g, d)
    return g
def det_int(A):
    n = len(A)
    if n == 0: return 1
    return det_lap(A)
def det_lap_dead(A):
    n = len(A) if A else 0
    M = [list(r) for r in A] if A else []
    for c in range(n):
        p = next((i for i in range(c, n) if M[i][c]), None)
        if p is None: return 0
        if p != c:
            M[c], M[p] = M[p], M[c]; sign = -sign
        for i in range(c + 1, n):
            if M[i][c]:
                qn, qd0 = M[i][c], M[c][c]
                M[i] = [a * qd0 - b * qn for a, b in zip(M[i], M[c])] if False else M[i]
                for j in range(n):
                    M[i][j] = M[i][j] * M[c][c] - M[c][j] * M[i][c] if False else M[i][j]
        # exact Bareiss
        for i in range(c + 1, n):
            for j in range(c + 1, n):
                pass
        break
    # simpler: recursive Laplace for tiny sizes
    return det_lap(A) if n else 1
def det_lap(A):
    n = len(A)
    if n == 1: return A[0][0]
    if n == 2: return A[0][0]*A[1][1] - A[0][1]*A[1][0]
    tot = 0
    for j in range(n):
        sub = [[A[i][jj] for jj in range(n) if jj != j] for i in range(1, n)]
        tot += ((-1)**j) * A[0][j] * det_lap(sub)
    return tot
rng = random.Random(1)
ok_self = True
for trial in range(6):
    A = [[rng.randint(0, 2) for _ in range(5)] for _ in range(4)]
    d = [x for x in snf(A) if x]
    prod = []
    run = 1
    from math import prod as iprod
    D = [gcd_minors(A, k) for k in range(1, min(4, 5) + 1)]
    factors = []
    prev = 1
    for Dk in D:
        if Dk == 0: break
        factors.append(Dk // prev); prev = Dk
    if sorted(x for x in factors if x > 0) != sorted(d):
        ok_self = False
        print("  SNF SELFTEST MISMATCH", A, d, factors)
print(" SNF self-test (vs determinantal divisors):", "PASS" if ok_self else "FAIL")

rk = {p: rank_modp(rows_m, p) for p in (2, 3, 5, 7)}
print(" rank mod p:", rk)
diag = [d for d in snf(rows_m) if d]
print(" SNF diag:", diag)
print(" torsion entries:", [d for d in diag if d > 1])
oriented_diag = [d for d in snf(oriented_rows_m) if d]
print(" oriented magnitude-matrix SNF diag:", oriented_diag)

# the unique left-kernel class: whose parity is the only possible obstruction
from exact_linalg import rational_nullspace, transpose
lk = rational_nullspace(transpose(rows_m))
print(" left nullspace over Q: dim", len(lk))
from math import lcm
for v in lk:
    den = lcm(*[x.denominator for x in v])
    w = [int(x * den) for x in v]
    g = 0
    from math import gcd
    for x in w: g = gcd(g, abs(x))
    w = [x // g for x in w]
    cells = list(s["rowcells"])
    supp = [(i, 'G' if cells[i][0] in GOAL_CELLS else 'J', cells[i][0])
            for i, x in enumerate(w) if x % 2]
    print("  primitive left-kernel vector:", w)
    print("  its mod-2 support (idx,kind,cell):", supp)
    b = rhs_m
    print("  phi.b over Z =", sum(x * y for x, y in zip(w, b)),
          " mod 2 =", sum(x * y for x, y in zip(w, b)) % 2)
# rim-edge leg shapes and hub/rim identification
print(" hub gadget id:", hub, "(seed check: incidence 2 =",
      bin(masks[hub] & goal_mask).count("1"), ")")
for i in range(6):
    g, h = order[i], order[(i + 1) % 6]
    lm = tuple(len(legs[g][k] & legs[h][k]) for k in range(3))
    pg, ph = gadgets[g], gadgets[h]
    prof = "".join(str(len(x)) for x in pg), "".join(str(len(x)) for x in ph)
    meets_leg = [k for k in range(3) if legs[g][k] & legs[h][k]]
    print(f"  rim edge ({g},{h}) profiles {prof} leg-meets {lm} "
          f"shared legs {''.join('ABC'[k] for k in meets_leg)}")
# augmented matrix [M | rhs] mod 2 vs the homogeneous one: RHS membership
aug = [r + [b] for r, b in zip(rows_m, rhs_m)]
print(" rank_2(M) =", rank_modp(rows_m, 2), " rank_2([M|b]) =", rank_modp(aug, 2),
      " (feasible iff equal)")
rQ = rank_modp(rows_m, 1000003)
print(" rational rank (large prime) =", rQ, "; kernel over Q has dim", 36 - rQ,
      "; GF(2) kernel dim =", 36 - rk[2])

# ------------------------------------------------- 5. atom orbits + census
print()
print("=" * 70)
print("5. ATOM STRATA, ORBIT COLLAPSE, HINGE COVERAGE")
print("=" * 70)
syz = load_syzygies("u2_syzygies_w4.json")
w3 = [tuple(sorted(map(int, a))) for a in syz[3]]
w4 = [tuple(sorted(map(int, a))) for a in syz[4]]
print(" atoms loaded:", len(w3), "weight-3;", len(w4), "weight-4")
atidx = {a: i for i, a in enumerate(w3)}
seen = set(); orbs = []
for i0, a in enumerate(w3):
    if i0 in seen: continue
    orb = set()
    for p in g16:
        img = tuple(sorted(p[i] for i in a))
        orb.add(atidx[img])
    seen |= orb; orbs.append(sorted(orb))
strata = Counter(len(o) for o in orbs)
print(" G16 orbit strata on weight-3 atoms:", dict(sorted(strata.items())),
      "; total orbits =", len(orbs))
w3mask = {a: sum(1 << i for i in a) for a in w3}
w3set = set(w3mask.values())
w4mask = {a: sum(1 << i for i in a) for a in w4}
rng2 = random.Random(3)
hinge_ok = 0
for a in rng2.sample(w4, 400):
    ma = w4mask[a]
    if any((ma ^ t) in w3set for t in w3mask.values()):
        hinge_ok += 1
print(f" hinge coverage spot-check: {hinge_ok}/400 sampled weight-4 atoms are "
      f"XOR of two weight-3 atoms (theory-2 S7.1 says all)")
# stabilizer of leader L inside G16 (the per-leader invariance group)
stab = [p for p in g16 if tuple(sorted(p[i] for i in L)) == L]
print(f" |G16| = {len(g16)}, |Stab(L0)| = {len(stab)}")
seen = set(); sorbs = []
for i0, a in enumerate(w3):
    if i0 in seen: continue
    orb = set()
    for p in stab:
        img = tuple(sorted(p[i] for i in a))
        orb.add(atidx[img])
    seen |= orb; sorbs.append(sorted(orb))
sstrat = Counter(len(o) for o in sorbs)
print(" Stab(L0) orbit strata on weight-3 atoms:", dict(sorted(sstrat.items())),
      "; total =", len(sorbs))

# classification constancy on orbits
def classify(word):
    ok, d = sign_system(word)
    if not ok: return ("dirty", None, None)
    if d["kdim"] is None: return ("infeasible", None, None)
    part, ker = d["part"], d["ker"]
    if not (0 <= d["kdim"] <= 20):
        return ("clean", d["kdim"], None)
    w2 = part; bestw = bin(w2).count("1"); prev = 0
    for step in range(1, 1 << d["kdim"]):
        b = step ^ (step >> 1); db = b ^ prev; prev = b
        fb = (db & -db).bit_length() - 1; w2 ^= ker[fb]
        pc = bin(w2).count("1")
        if pc < bestw: bestw = pc
    return ("clean", d["kdim"], bestw)
labels = {}
for i, a in enumerate(w3):
    labels[i] = classify(tuple(sorted(set(L) ^ set(a))))
viol = sum(1 for o in orbs if len({labels[i] for i in o}) > 1)
print(f" [fixed leader] G16-orbits with non-constant classification: {viol} "
      f"(expected nonzero: G16 moves the leader)")
viol2 = sum(1 for o in sorbs if len({labels[i] for i in o}) > 1)
summ = Counter()
for o in sorbs:
    summ[labels[o[0]]] += 1
print(f" classification constant on all {len(sorbs)} Stab(L0)-orbits: {viol2 == 0}")
print(" classification summary (per Stab-orbit):", dict(summ))
print(f" -> the 3,000-atom census per leader collapses to {len(sorbs)} probes "
      f"(factor {3000/len(sorbs):.1f}x)")

# sampled SNF census over clean shifted words: does torsion EVER appear?
print("\n sampled SNF census over clean shifted words (Stab-orbit reps):")
tor = Counter(); tor_mult = Counter(); kgap = Counter(); nsn = 0
oriented_tor = Counter(); snf_comparison = Counter()
partial_linear_counterexample = None
for o in sorbs:
    lab = labels[o[0]]
    if lab[0] != "clean":
        continue
    nsn += 1
    w = tuple(sorted(set(L) ^ set(w3[o[0]])))
    ok2, d2 = sign_system(w)
    vmap = d2["vid"]
    rows2 = []
    oriented_rows2 = []
    for p2, vv in d2["rowcells"]:
        aa, bb, cc = cell_to_abc(p2)
        dense = [0] * len(vmap)
        oriented = [0] * len(vmap)
        for side, g2 in enumerate(vv):
            for leg, e in ((0, aa), (1, bb), (2, cc)):
                dense[vmap[(g2, leg, e)]] = 1
                oriented[vmap[(g2, leg, e)]] = 1 if side == 0 else -1
        rows2.append(dense)
        oriented_rows2.append(oriented)
    dg = [x for x in snf(rows2) if x]
    dg_oriented = [x for x in snf(oriented_rows2) if x]
    tor[max(dg) if dg else 0] += 1
    tor_mult[tuple(sorted(x for x in dg if x > 1))] += 1
    oriented_tor[tuple(sorted(x for x in dg_oriented if x > 1))] += 1
    snf_comparison[(tuple(sorted(x for x in dg if x > 1)),
                    tuple(sorted(x for x in dg_oriented if x > 1)))] += 1
    kgap[(len(vmap) - rank_modp(rows2, 2)) - (len(vmap) - rank_modp(rows2, 1000003))] += 1
    if partial_linear_counterexample is None:
        overlaps = [
            (len(cells_of(g2) & cells_of(h2)), g2, h2)
            for g2, h2 in itertools.combinations(w, 2)
        ]
        omega, g2, h2 = max(overlaps)
        if omega > 1:
            partial_linear_counterexample = (w, (g2, h2), omega)
print(f" {nsn} clean words; max SNF entry histogram: {dict(tor)} ")
print(f" full SNF torsion multisets (all invariant factors > 1): {dict(tor_mult)}")
print(f" (GF(2)-kernel dim) - (Q-kernel dim) histogram: {dict(kgap)} "
      f"(for this auxiliary unsigned integer lift)")
print(" oriented magnitude-matrix torsion multisets:", dict(oriented_tor))
print(" unsigned-sign / oriented-magnitude torsion pairs:", dict(snf_comparison))
print(" clean but not partial-linear witness:", partial_linear_counterexample)

# action of Stab(L0) on the rim cycle: rotations only or also reflections?
print("\n Stab(L0) action on the rim 6-cycle:")
pos = {g: i for i, g in enumerate(order)}
for pi, p in enumerate(stab):
    img = [pos[p[g]] for g in order]
    steps = [(img[i + 1] - img[i]) % 6 for i in range(5)]
    kind = "rotation" if set(steps) == {1} else \
           ("reflection" if set(steps) == {5} else "other")
    print(f"  stab elem {pi}: order-image {img} -> {kind}")
# do all four leaders have the same cover game? verify covers per leader
print("\n covers per leader (min-slices, #covers):")
for Li in leaders:
    bx = {g: cells_of(g) for g in Li}
    hb = next(g for g in Li if bin(masks[g] & goal_mask).count("1") == 2)
    meets = []
    for g, h in itertools.combinations(Li, 2):
        m = bx[g] & bx[h]
        if m: meets.append((g, h, m))
    pfs = {}
    for g in Li:
        outs = []
        for k in range(3):
            djj = defaultdict(set); dgg = defaultdict(set)
            for p2 in bx[g]:
                e = cell_to_abc(p2)[k]
                (dgg if p2 in GOAL_CELLS else djj)[e].add(p2)
            for e, js in djj.items():
                if not dgg.get(e) and js:
                    outs.append((k, e, frozenset(js)))
        pfs[g] = outs
    E = [frozenset((g, h)) for g, h, m in meets]
    ce = {}
    for g, h, m in meets:
        for p2 in m: ce[p2] = frozenset((g, h))
    rm = [g for g in Li if g != hb]
    cnt = Counter()
    for combo in itertools.product(*([[None] + pfs[g] for g in rm])):
        cov2 = Counter(); u2 = 0
        for g, ch in zip(rm, combo):
            if ch is None: continue
            u2 += 1
            for p2 in ch[2]: cov2[ce[p2]] += 1
        if len(cov2) == len(E) and all(v == 1 for v in cov2.values()):
            cnt[u2] += 1
    print("  leader", Li[0], ":", dict(cnt))

# ------------------------------------ 6. chart group on the goal cube
print()
print("=" * 70)
print("6. ORDER-48 CHART GROUP = FULL GOAL-CUBE AUTOMORPHISM GROUP")
print("=" * 70)
chart_group, _ = _chart_action(keys)
identity = tuple(range(len(keys)))

def compose(left, right):
    return tuple(left[right[i]] for i in range(len(keys)))

def permutation_order(permutation):
    value = identity
    for exponent in range(1, 49):
        value = compose(permutation, value)
        if value == identity:
            return exponent
    raise AssertionError("chart element order does not divide 48")

center = [
    p for p in chart_group
    if all(compose(p, q) == compose(q, p) for q in chart_group)
]
leader_kernel = [
    p for p in chart_group
    if all(tuple(sorted(p[g] for g in Li)) == Li for Li in leaders)
]
central_inversion = next(p for p in leader_kernel if p != identity)

goal_vertices = {}
for index, (fa, fb, fc) in enumerate(gadgets):
    if tuple(map(len, (fa, fb, fc))) != (1, 1, 1):
        continue
    if not (masks[index] & goal_mask):
        continue
    a = next(iter(fa)); b = next(iter(fb)); c = next(iter(fc))
    i, j = a; k = b[1]
    assert b[0] == j and c == (i, k)
    goal_vertices[index] = (i, j, k)

def cube_edge(left, right):
    return sum(a != b for a, b in zip(left, right)) == 1

assert len(goal_vertices) == 8
assert all({p[i] for i in goal_vertices} == set(goal_vertices) for p in chart_group)
assert all(
    cube_edge(goal_vertices[i], goal_vertices[j])
    == cube_edge(goal_vertices[p[i]], goal_vertices[p[j]])
    for p in chart_group for i in goal_vertices for j in goal_vertices
)
goal_actions = {
    tuple(p[i] for i in sorted(goal_vertices)) for p in chart_group
}
assert len(goal_actions) == 48
assert all(
    goal_vertices[central_inversion[i]] == tuple(1 - x for x in goal_vertices[i])
    for i in goal_vertices
)
print(" chart element-order histogram:", dict(Counter(map(permutation_order, chart_group))))
print(" center size:", len(center), "; leader-action kernel size:", len(leader_kernel),
      "; faithful goal-cube action size:", len(goal_actions))
print(" central kernel acts on canonical leader as:",
      {g: central_inversion[g] for g in L})
print(" central kernel acts on goal vertices by bitwise complement:",
      all(goal_vertices[central_inversion[i]] == tuple(1 - x for x in goal_vertices[i])
          for i in goal_vertices))
print(f"\ntotal time {time.time()-t0:.1f}s")
