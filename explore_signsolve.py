"""Solve the SIGNED cancellation system for the 7 Strassen gadgets and expose
how the overlap topology forces the subtraction budget.

Model (rank-1 sign tensor per gadget):
  cell sign of (a,b,c) in gadget i  =  sA_i[a] * sB_i[b] * sC_i[c],  each s in {+/-1}.
Taking log2-signs (call them alpha,beta,gamma in GF(2), 1 = "negative"):
  cell-bit(a,b,c;i) = alpha_i[a] + beta_i[b] + gamma_i[c]   (mod 2)

Constraints:
  GOAL cell, covered only by gadget i  ->  cell-bit = 0   (sign must be +1)
  JUNK cell, shared by gadgets i,j    ->  cell-bit(i) + cell-bit(j) = 1  (opposite)

This is a linear system over GF(2). We:
  1. build it,
  2. find its solution affine space (particular + kernel),
  3. minimize Hamming weight (= fewest negative factor entries = subtraction budget),
  4. decompose each solution into INPUT-corner signs (sA*sB, the user's 14/6 split)
     and OUTPUT signs (sC, the "gluing" side),
  5. show, per gadget, how many factor-flips suffice to cover its junk overlaps.
"""

from collections import defaultdict
from itertools import combinations, product

GADGETS = [
    (("A11", "A22"), ("B11", "B22"), ("C11", "C22")),
    (("A21", "A22"), ("B11",),       ("C21", "C22")),
    (("A11",),       ("B12", "B22"), ("C12", "C22")),
    (("A22",),       ("B11", "B21"), ("C11", "C21")),
    (("A11", "A12"), ("B22",),       ("C11", "C12")),
    (("A11", "A21"), ("B11", "B12"), ("C22",)),
    (("A12", "A22"), ("B21", "B22"), ("C11",)),
]
GOAL = {(f"A{i}{j}", f"B{j}{k}", f"C{i}{k}")
        for i in (1, 2) for j in (1, 2) for k in (1, 2)}

def box_cells(g):
    a, b, c = g
    return {(x, y, z) for x in a for y in b for z in c}

# variable index: (i, leg, entry)  leg in 'A','B','C'
var_index = {}
def vid(key):
    if key not in var_index:
        var_index[key] = len(var_index)
    return var_index[key]
for i, g in enumerate(GADGETS):
    for entry in g[0]: vid((i, "A", entry))
    for entry in g[1]: vid((i, "B", entry))
    for entry in g[2]: vid((i, "C", entry))
NV = len(var_index)

# cell -> covering gadgets
cell_cov = defaultdict(list)
boxes = [box_cells(g) for g in GADGETS]
for i, cells in enumerate(boxes):
    for cell in cells:
        cell_cov[cell].append(i)

rows = []  # each row = (set of var-ids with coefficient 1, rhs)
for cell, gs in cell_cov.items():
    if cell in GOAL:
        # covered by exactly one gadget (verified earlier); its cell-bit must be 0
        i = gs[0]
        a, b, c = cell
        rows.append(({vid((i, "A", a)), vid((i, "B", b)), vid((i, "C", c))}, 0))
    else:
        # junk, shared by exactly two gadgets; xor of their cell-bits must be 1
        i, j = gs
        a, b, c = cell
        s = {vid((i, "A", a)), vid((i, "B", b)), vid((i, "C", c)),
             vid((j, "A", a)), vid((j, "B", b)), vid((j, "C", c))}
        rows.append((s, 1))

# ---- Gaussian elimination over GF(2): find particular solution + kernel ----
def solve(eqs, nv):
    # copy
    M = [(set(s), r) for s, r in eqs]
    pivot_of = {}
    used = [False] * len(M)
    order = []
    for col in range(nv):
        piv = next((k for k in range(len(M)) if not used[k] and col in M[k][0]), None)
        if piv is None:
            continue
        used[piv] = True
        pivot_of[col] = piv
        order.append(col)
        for k in range(len(M)):
            if k != piv and col in M[k][0]:
                M[k] = (M[k][0].symmetric_difference(M[piv][0]), M[k][1] ^ M[piv][1])
    # consistency
    for k in range(len(M)):
        if not used[k] and M[k][1] == 1:
            return None, None
    # particular: pivot vars = rhs, free vars = 0
    particular = [0] * nv
    for col, piv in pivot_of.items():
        particular[col] = M[piv][1]
    # kernel basis: for each free var, flip it and the pivots it touches
    free = [c for c in range(nv) if c not in pivot_of]
    kernel = []
    for f in free:
        vec = [0] * nv
        vec[f] = 1
        for col, piv in pivot_of.items():
            if f in M[piv][0]:
                vec[col] = 1
        kernel.append(vec)
    return particular, kernel

particular, kernel = solve(rows, NV)
print(f"variables: {NV}   equations: {len(rows)}")
if particular is None:
    print("INFEASIBLE"); raise SystemExit
print(f"particular solution exists; kernel dimension: {len(kernel)}")
print(f"solution space size: 2^{len(kernel)} = {2**len(kernel)}")

# ---- minimize Hamming weight over the affine space ----
best = None
best_meta = None
# enumerate kernel combinations (small)
for bits in range(1 << len(kernel)):
    sol = particular[:]
    for k in range(len(kernel)):
        if (bits >> k) & 1:
            for v in range(NV):
                sol[v] ^= kernel[k][v]
    w = sum(sol)
    if best is None or w < best:
        best = w
        best_meta = (bits, sol[:])

def decode(sol):
    """Return per-gadget (A-signs, B-signs, C-signs) as dicts entry->{+/-1}."""
    out = []
    for i, g in enumerate(GADGETS):
        sA = {e: (-1 if sol[vid((i,"A",e))] else 1) for e in g[0]}
        sB = {e: (-1 if sol[vid((i,"B",e))] else 1) for e in g[1]}
        sC = {e: (-1 if sol[vid((i,"C",e))] else 1) for e in g[2]}
        out.append((sA, sB, sC))
    return out

print(f"\nminimal subtraction budget (fewest negative factor entries): {best}")
sol = best_meta[1]
signs = decode(sol)

print("\nper-gadget factor signs in a min-weight solution:")
tot_corner_neg = 0
for i, g in enumerate(GADGETS):
    sA, sB, sC = signs[i]
    Astr = "".join(("+" if sA[e] > 0 else "-") + e[1:] for e in g[0])
    Bstr = "".join(("+" if sB[e] > 0 else "-") + e[1:] for e in g[1])
    Cstr = "".join(("+" if sC[e] > 0 else "-") + e[1:] for e in g[2])
    # input corner signs (sA*sB)
    corners = [sA[a] * sB[b] for a in g[0] for b in g[1]]
    npos = sum(1 for x in corners if x > 0)
    nneg = sum(1 for x in corners if x < 0)
    tot_corner_neg += nneg
    print(f"  gadget {i}: A=[{Astr}] B=[{Bstr}] C=[{Cstr}]  "
          f"input-corners {npos}+/ {nneg}-   output-neg {sum(1 for e in g[2] if sC[e]<0)}")
print(f"\ntotal negative INPUT corners across 7 gadgets: {tot_corner_neg}  "
      f"(of 20)  -> {20-tot_corner_neg}+ / {tot_corner_neg}-")

# ---- per-gadget: how many junk-overlap cells, and slice-cover number ----
print("\njunk-overlap cells per gadget, grouped by the factor-slice they sit in:")
for i, g in enumerate(GADGETS):
    junk = [cell for cell, gs in cell_cov.items()
            if cell not in GOAL and i in gs]
    byA = defaultdict(int); byB = defaultdict(int); byC = defaultdict(int)
    for a, b, c in junk:
        byA[a] += 1; byB[b] += 1; byC[c] += 1
    # a single factor flip on leg L entry e covers all junk in that slice
    coverA = len(byA); coverB = len(byB); coverC = len(byC)
    print(f"  gadget {i}: {len(junk)} junk overlaps | "
          f"distinct A-slices={coverA} B-slices={coverB} C-slices={coverC} | "
          f"min factor-flips to hit all junk ~ {min(coverA,coverB,coverC)}")

# ---- global: budget vs overlap topology ----
print("\nSUMMARY OF THE INTERPLAY:")
print(f"  12 junk-overlap edges (the wheel W_7), each demands opposite signs.")
print(f"  minimal total factor-subtractions to satisfy all 12: {best}")
print(f"  ratio cancellations-per-subtraction = 12 / {best} = {12/best:.2f}")
