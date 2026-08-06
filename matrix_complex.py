#!/usr/bin/env python3
"""
matrix_complex.py -- the naive n x n matmul complex, generalizing the 2x2 cube.

Layer j (inner index j, "j-th column of A" = "j-th row of B"):
    vertices  A_{ij} (white) and B_{jk} (black), i,k = 1..n
    edges     ALL A-B pairs in the layer = K_{n,n}:   n^2 product edges per layer,
              edge {A_ij, B_jk} is labeled by the output entry C_ik it feeds.

Total over the n layers: 2n^2 vertices, n^3 edges  -- the n^3 naive products.

n=2 coincidence: 2n^2 = n^3  <=>  n = 2,  i.e.  K_{2,2} = C_4 (square = cube rim).
For n=3 each layer is K_{3,3} = hexagonal cycle + its 3 diameters ("chords");
K_{3,3} is nonplanar (Kuratowski's utility graph) but embeds on the TORUS with
3 hexagonal faces (V-E+F = 6-9+3 = 0): the hexagons survive -- as faces.

The zero apex O: cone each layer's edges into triangles; C_ik = the n-fan of
triangles taking the single edge {A_ij, B_jk} from each layer j ("one triangle
from each loop"). Checked numerically below.
"""

from math import ceil
from itertools import combinations

def build(n):
    layers = []
    for j in range(1, n + 1):
        A = [f"A{i}{j}" for i in range(1, n + 1)]
        B = [f"B{j}{k}" for k in range(1, n + 1)]
        edges = {}
        for i, a in enumerate(A, 1):
            for k, b in enumerate(B, 1):
                edges[frozenset((a, b))] = f"C{i}{k}"
        layers.append((j, A, B, edges))
    return layers

def hexagon_cycle(n):
    """canonical 2n-gon: A1 - B1 - A2 - B2 - ... - An - Bn - (back)."""
    cyc = [f"A{i}{j}" for i in range(1, n + 1) for j in [0]]  # placeholder
    return cyc  # not used; cycle built inline below

def layer_cycle(n, j):
    vs = []
    for i in range(1, n + 1):
        vs += [f"A{i}{j}", f"B{j}{i}"]
    return {frozenset((vs[t], vs[(t + 1) % (2 * n)])) for t in range(2 * n)}

print("=" * 72)
print("LAYER STRUCTURE: K_{n,n} = cycle + chords; the n=2 coincidence")
print("=" * 72)
for n in (2, 3, 4):
    L = build(n)
    per = n * n
    total = n * per
    cyc = layer_cycle(n, 1)
    layer_edges = set(L[0][3])
    chords = layer_edges - cyc
    print(f"n={n}: {n} layers, {2*n} vertices per layer, {per} product edges per layer "
          f"(K_{{{n},{n}}}), total edges = {total} = n^3 products  "
          f"[2n^2 == n^3 ? {2*n*n == total}]")
    print(f"      canonical {2*n}-gon uses {len(cyc)} edges; leftover chords: "
          f"{sorted(sorted(e) for e in chords)}")
    # position of each vertex on the canonical 2n-gon cycle
    vs1 = []
    for i in range(1, n + 1):
        vs1 += [f"A{i}1", f"B1{i}"]
    pos = {v: t for t, v in enumerate(vs1)}
    segs = []
    for e in sorted(chords):
        a, b = sorted(e)
        d = abs(pos[a] - pos[b])
        d = min(d, 2 * n - d)
        segs.append(f"{sorted(e)} cycle-distance {d}" + (" (diameter!)" if d == n else ""))
    print(f"      chords are: {segs}")

print()
print("=" * 72)
print("n=3: EULER CHARACTERISTIC OF A LAYER  (hexagons = torus faces)")
print("=" * 72)
j, A, B, edges = build(3)[0]
Vn, En = 6, 9
F = 2 - 0  # we want chi = 0 (torus): F = E - V + chi => chi=0 => F=3
F_torus = En - Vn
deg_sum = 2 * En
print(f"K_3,3 on the torus: V={Vn}, E={En}, F={F_torus} faces, chi = {Vn-En+F_torus}")
print(f"2E = {deg_sum} = {F_torus} faces x {deg_sum//F_torus} sides  -> all faces are hexagons")
print("Ringel's formula  genus(K_{m,m}) = ceil((m-2)^2/4):")
print("   " + "  ".join(f"K_{{{m},{m}}}:g={ceil((m-2)**2/4)}" for m in range(2, 11)))

print()
print("=" * 72)
print("n=3: THE 9 OUTPUT FANS PARTITION ALL 27 PRODUCT EDGES")
print("=" * 72)
L3 = build(3)
fans = {}
for i in range(1, 4):
    for k in range(1, 4):
        fan = [frozenset((f"A{i}{j}", f"B{j}{k}")) for j in range(1, 4)]
        fans[f"C{i}{k}"] = fan
all_e = [e for _, _, _, ed in L3 for e in ed]
flat = [e for fan in fans.values() for e in fan]
assert len(flat) == len(all_e) and set(flat) == set(all_e), "fans must partition the edges"
for c, fan in sorted(fans.items()):
    print(f"  {c} <- " + " + ".join("*".join(sorted(e)) for e in fan))
print(f"  partition check: {len(flat)} fan-edges == {len(all_e)} layer-edges  OK")
formula = lambda: None

print()
print("=" * 72)
print("NUMERIC SANITY: computing C through the apex fans reproduces AxB")
print("=" * 72)
import random
rnd = random.Random(7)
Am = [[rnd.randint(-5, 9) for _ in range(3)] for _ in range(3)]
Bm = [[rnd.randint(-5, 9) for _ in range(3)] for _ in range(3)]

def entry_value(name):
    mat, i, k = name[0], int(name[1]), int(name[2])
    return (Am if mat == "A" else Bm)[i - 1][k - 1]

Cfans = {}
for c, fan in fans.items():
    Cfans[c] = sum(entry_value(next(v for v in e if v[0] == "A")) *
                   entry_value(next(v for v in e if v[0] == "B")) for e in fan)
Ctrue = [[sum(Am[i][j] * Bm[j][k] for j in range(3)) for k in range(3)] for i in range(3)]
ok = all(Cfans[f"C{i+1}{k+1}"] == Ctrue[i][k] for i in range(3) for k in range(3))
print(f"  A = {Am}")
print(f"  B = {Bm}")
print(f"  C via fans = {[[Cfans[f'C{i+1}{k+1}'] for k in range(3)] for i in range(3)]}")
print("  exact match:", ok)

print()
print("=" * 72)
print("SUMMARY TABLE")
print("=" * 72)
print(f"{'n':>3} {'layers':>7} {'verts':>6} {'edges=n^3':>10} {'fan size':>9} "
      f"{'layer':>7} {'layer genus':>12}")
for n in range(2, 8):
    print(f"{n:>3} {n:>7} {2*n*n:>6} {n**3:>10} {n:>9} "
          f"K_{n},{n:>3} {ceil((n-2)**2/4):>9}")
