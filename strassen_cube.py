#!/usr/bin/env python3
"""
strassen_cube.py -- Strassen's 2x2 matrix algorithm as a configuration on a cube.

The "cellular bilinear complex" model:

  * 0-cells (vertices): the 8 entries of A and B, each carrying its scalar value.
  * 1-cells: bichromatic edges {A-entry, B-entry} carry the PRODUCT a*b.
             monochromatic edges (both endpoints in A, or both in B) carry oriented
             SUMS/DIFFERENCES -- the "addition wires".
  * 2-cells: oriented triangles carry the SUM of their boundary edge values.
  * an apex 0-cell O with value 0, sitting between the two opposite faces:
    every product edge closes to a triangle for free (edges to O have value 0),
    so sums become 2-cell boundaries. The two pyramids joined at O are exactly the
    cones over the two naive rims; each C-entry is a pair of triangles joined at O.

Coordinate placement of the cube:
  top face (z=1):  A11 - B11 - A21 - B12  (cyclic)   <- user's first square
  bottom (z=0):    A12 - B21 - A22 - B22             <- "the rest", opposite side
Vertical edges then connect same-matrix elements (A<->A, B<->B).

This script verifies, in exact integer arithmetic:
  (1) naive multiplication = the 8 edges of the two opposite face rims;
      each C entry pairs "parallel" edges (same cyclic position), i.e. a triangle
      pair joined at the apex O.
  (2) Strassen's 7 products = 3 square loops + 4 triangles, geometrically:
        - M6, M7: the top and bottom rims (signed), wires = face diagonals
        - M1:     an interior rectangular slice through the cube center,
                  wires = two SPACE diagonals  =>  M1 = tr(A) * tr(B)
        - M2..M5: four triangles that TRIANGULATE the side faces x=1 and x=0,
                  and each triangle's third side is one of the four vertical
                  cube edges (the edges the naive algorithm does not use).
  (3) the full tensor identity: sum_g (A-form) x (B-form) x (C-form) = <2,2,2>.
  (4) the face-triangulation cancellations behind C12 and C21.
"""

# ---------------------------------------------------------------- cube data

V = {
    # top face, cyclic order: A11 - B11 - A21 - B12
    "A11": (0, 0, 1), "B11": (1, 0, 1), "A21": (1, 1, 1), "B12": (0, 1, 1),
    # bottom face, cyclic order: A12 - B21 - A22 - B22
    "A12": (0, 0, 0), "B21": (1, 0, 0), "A22": (1, 1, 0), "B22": (0, 1, 0),
}
TOP = ("A11", "B11", "A21", "B12")
BOT = ("A12", "B21", "A22", "B22")


def matrix(name):        # 'A11' -> 'A'
    return name[0]

def indices(name):       # 'A21' -> (2, 1)
    return int(name[1]), int(name[2])

def color(name):         # bipartite coloring: white = A-side, black = B-side
    return matrix(name)

def c_entry(a, b):
    """Product A_ij * B_lk contributes to C_ik iff j == l; else None."""
    a, b = sorted((a, b), key=matrix)   # route by matrix name: 'A..' first
    (i, j), (l, k) = indices(a), indices(b)
    return f"C{i}{k}" if j == l else None

def d2(p, q):
    return sum((p[i] - q[i]) ** 2 for i in range(3))

def sub(p, q): return tuple(p[i] - q[i] for i in range(3))
def dot(p, q): return sum(p[i] * q[i] for i in range(3))
def cross(p, q):
    return (p[1]*q[2]-p[2]*q[1], p[2]*q[0]-p[0]*q[2], p[0]*q[1]-p[1]*q[0])
def midpoint(p, q): return tuple((p[i] + q[i]) / 2 for i in range(3))

def plane_of(names):
    """Exact plane through >=3 vertices; returns ((nx,ny,nz), d), sign-normalized."""
    pts = [V[n] for n in names]
    n = cross(sub(pts[1], pts[0]), sub(pts[2], pts[0]))
    if n == (0, 0, 0):
        return None
    first = next(a for a in n if a)
    if first < 0:
        n = tuple(-a for a in n)
    d = dot(n, pts[0])
    assert all(dot(n, p) == d for p in pts), f"not coplanar: {names}"
    return n, d


# ------------------------------------------------- (1) naive = the two rims

def cyclic_edges(face):
    return [frozenset((face[i], face[(i + 1) % 4])) for i in range(4)]

top_rim, bot_rim = cyclic_edges(TOP), cyclic_edges(BOT)

print("=" * 72)
print("(1) NAIVE MULTIPLICATION = TWO OPPOSITE RIMS, PAIRED THROUGH THE APEX O")
print("=" * 72)

# every pair of vertices at graph distance 1 on the cube:
all_edges = [frozenset((u, w)) for u in V for w in V
             if u < w and d2(V[u], V[w]) == 1]
assert len(all_edges) == 12, "a cube has 12 edges"

verticals = [e for e in all_edges
             if len({color(x) for x in e}) == 1]     # monochromatic
rim_edges = [e for e in all_edges
             if len({color(x) for x in e}) == 2]     # bichromatic
assert len(verticals) == 4 and len(rim_edges) == 8
print(f"12 cube edges = 8 bichromatic (A-B) rim edges + 4 monochromatic verticals.")

for face_rim, name in ((top_rim, "top"), (bot_rim, "bottom")):
    cs = [c_entry(*e) for e in face_rim]
    print(f"  {name:6s} rim: " + ", ".join(f"{sorted(e)} -> {c}" for e, c in zip(face_rim, cs)))
    assert sorted(cs) == ["C11", "C12", "C21", "C22"]

# pairing: same cyclic position on the two faces hits the same C entry
for k in range(4):
    ct, cb = c_entry(*top_rim[k]), c_entry(*bot_rim[k])
    assert ct == cb
    print(f"  {ct}: triangle pair at O: ({sorted(top_rim[k])}, O) + ({sorted(bot_rim[k])}, O)")
print("  -> each C entry = pair of triangles joined at the zero apex: CONFIRMED.\n")


# ------------------------------------------------------------- the 7 gadgets

# gadget name -> (A-form, B-form, C-form), forms as sparse dicts of +-1
GADGETS = {
    "M1": ({"A11": +1, "A22": +1}, {"B11": +1, "B22": +1}, {"C11": +1, "C22": +1}),
    "M2": ({"A21": +1, "A22": +1}, {"B11": +1},            {"C21": +1, "C22": -1}),
    "M3": ({"A11": +1},            {"B12": +1, "B22": -1}, {"C12": +1, "C22": +1}),
    "M4": ({"A22": +1},            {"B21": +1, "B11": -1}, {"C11": +1, "C21": +1}),
    "M5": ({"A11": +1, "A12": +1}, {"B22": +1},            {"C11": -1, "C12": +1}),
    "M6": ({"A21": +1, "A11": -1}, {"B11": +1, "B12": +1}, {"C22": +1}),
    "M7": ({"A12": +1, "A22": -1}, {"B21": +1, "B22": +1}, {"C11": +1}),
}


def describe_plane(plane):
    if plane is None:
        return "degenerate"
    n, d = plane
    label = {(0, 0, 1): f"{'top' if d else 'bottom'} face z={d}",
             (1, 0, 0): f"side face x={d}",
             (0, 1, 0): f"side face y={d}",
             (0, 1, 1): "interior rectangular slice y+z=1 (through cube center)"}
    return label.get(n, f"plane {n}={d}")

print("=" * 72)
print("(2) THE 7 GADGETS: 3 SQUARE LOOPS + 4 TRIANGLES")
print("=" * 72)

wires = {}
for name, (fa, fb, fc) in GADGETS.items():
    sa, sb, sc = sorted(fa), sorted(fb), sorted(fc)
    kind = "square loop K_{2,2}" if (len(sa), len(sb)) == (2, 2) else \
           "triangle (charged vertex on a 2-leaf wire)" if 1 in (len(sa), len(sb)) else "?"
    # products expanded on the AB side
    prods = [(a, b) for a in sa for b in sb]
    # the addition wire(s): the sum-edge inside A-side and/or B-side support
    wa = frozenset(sa) if len(sa) == 2 else None
    wb = frozenset(sb) if len(sb) == 2 else None
    wires[name] = [w for w in (wa, wb) if w]
    pl = plane_of(sorted(set(sa) | set(sb)))

    def show(form):
        body = " ".join(f"{v:+d}{k}" for k, v in sorted(form.items()))
        return f"({body.strip()})"
    print(f"{name}: {show(fa)} x {show(fb)} -> {show(fc)}   [{kind}]")
    print(f"    endpoints {sorted(set(sa) | set(sb))} lie on {describe_plane(pl)}")
    for w in wires[name]:
        cls = {1: "vertical cube EDGE", 2: "FACE diagonal", 3: "SPACE diagonal"}
        a, b = sorted(w)
        print(f"    wire {sorted(w)}: {cls[d2(V[a], V[b])]}")

print("\n-- cross-checks on the wires --")
all_wires = [w for ws in wires.values() for w in ws]
assert len(all_wires) == len(set(all_wires)) == 10
# the four triangles' wires are precisely the four vertical edges
tri_wires = set(wires["M2"] + wires["M3"] + wires["M4"] + wires["M5"])
assert tri_wires == set(verticals), "V-gadget wires = the 4 vertical edges!"
print("* the 4 triangle wires are exactly the 4 vertical edges the naive algorithm ignores")
# M1: both wires are space diagonals through the cube center
m1a, m1b = wires["M1"]
assert all(d2(V[a], V[b]) == 3 for a, b in (sorted(m1a), sorted(m1b)))
assert midpoint(V[sorted(m1a)[0]], V[sorted(m1a)[1]]) == \
       midpoint(V[sorted(m1b)[0]], V[sorted(m1b)[1]]) == (0.5, 0.5, 0.5)
print("* M1's two wires are SPACE diagonals crossing at the cube center:")
print("    (A11+A22)(B11+B22) = tr(A) * tr(B)")
# M6/M7: wires are the two diagonals of the top/bottom faces
assert all(V[a][2] == V[b][2] == z    # both endpoints on the same horizontal face
           for g, z in (("M6", 1), ("M7", 0))
           for w in wires[g] for a, b in [sorted(w)])
print("* M6's wires are both diagonals of the top face; M7's of the bottom face")

print("\n-- the four triangles triangulate the side faces --")
x0 = {"M3", "M5"}
assert {V[p][0] for g in x0 for p in set(GADGETS[g][0]) | set(GADGETS[g][1])} == {0}
x1 = {"M2", "M4"}
assert {V[p][0] for g in x1 for p in set(GADGETS[g][0]) | set(GADGETS[g][1])} == {1}
diag0 = frozenset(("A11", "B22"))   # shared interior diagonal of face x=0
diag1 = frozenset(("B11", "A22"))   # shared interior diagonal of face x=1
print(f"* M3 u M5 = triangulation of face x=0 along shared diagonal {sorted(diag0)}")
print(f"* M2 u M4 = triangulation of face x=1 along shared diagonal {sorted(diag1)}")
# M1's rectangle shares those two diagonals
m1_prods = {frozenset((a, b)) for a in GADGETS["M1"][0] for b in GADGETS["M1"][1]}
assert {diag0, diag1} <= m1_prods and plane_of(sorted(set().union(*m1_prods))) == ((0, 1, 1), 1)
print("* M1's product-edges are a planar rectangle (y+z=1) whose diagonal edges are")
print("  exactly those two shared face diagonals\n")


# --------------------------------------- (3) exact tensor identity check

print("=" * 72)
print("(3) TENSOR IDENTITY: sum of the 7 rank-1 terms = <2,2,2>")
print("=" * 72)
A_names = [f"A{i}{j}" for i in (1, 2) for j in (1, 2)]
B_names = [f"B{i}{j}" for i in (1, 2) for j in (1, 2)]
C_names = [f"C{i}{j}" for i in (1, 2) for j in (1, 2)]

T_goal, T_strassen = {}, {}
for a in A_names:
    for b in B_names:
        for c in C_names:
            i, j = indices(a); l, k = indices(b); m, n = indices(c)
            T_goal[(a, b, c)] = int(i == m and j == l and k == n)
            T_strassen[(a, b, c)] = 0

for fa, fb, fc in GADGETS.values():
    for a, s1 in fa.items():
        for b, s2 in fb.items():
            for c, s3 in fc.items():
                T_strassen[(a, b, c)] += s1 * s2 * s3

assert T_strassen == T_goal, "Strassen decomposition does NOT reproduce <2,2,2>"
nnz = sum(T_goal.values())
print(f"all {len(T_goal)} tensor coefficients agree ({nnz} nonzero): CONFIRMED.\n")


# --------------------------------- (4) cancellations behind the easy outputs

print("=" * 72)
print("(4) FACE-TRIANGULATION CANCELLATIONS (interior edges cancel = d^2 = 0 style)")
print("=" * 72)

def expand(terms):
    """terms: list of (gadget, sign); returns expanded product dict {(a,b):coef}."""
    out = {}
    for g, s in terms:
        fa, fb, _ = GADGETS[g]
        for a, s1 in fa.items():
            for b, s2 in fb.items():
                key = tuple(sorted((a, b)))
                out[key] = out.get(key, 0) + s * s1 * s2
    return {k: v for k, v in out.items() if v}

recombination = {
    "C11": [("M1", +1), ("M4", +1), ("M5", -1), ("M7", +1)],
    "C12": [("M3", +1), ("M5", +1)],
    "C21": [("M2", +1), ("M4", +1)],
    "C22": [("M1", +1), ("M2", -1), ("M3", +1), ("M6", +1)],
}
naive = {"C11": [("A11","B11"),("A12","B21")], "C12": [("A11","B12"),("A12","B22")],
         "C21": [("A21","B11"),("A22","B21")], "C22": [("A21","B12"),("A22","B22")]}

for c, terms in recombination.items():
    ex = expand(terms)
    target = {tuple(sorted(p)): 1 for p in naive[c]}
    assert ex == target, c
    shared = {diag0, diag1} & set(
        frozenset((a, b)) for g, _ in terms
        for a in GADGETS[g][0] for b in GADGETS[g][1])
    note = f"  [interior diagonal {sorted(next(iter(shared)))} traversed both ways]" \
           if shared else ""
    pretty = " + ".join(f"{a}{b}" for (a, b), v in sorted(ex.items()) for _ in [0] if v == 1)
    print(f"{c} = {' '.join(f'({s:+d}){g}' for g, s in terms)}  ->  {pretty}{note}")

print("\nAll checks passed.")
print(f"Arithmetic count: 7 multiplications (one per gadget), "
      f"{sum(len(fa)+len(fb)-2 for fa, fb, _ in GADGETS.values())} pre-additions (wires), "
      f"{sum(len(terms)-1 for terms in recombination.values())} output additions.")
