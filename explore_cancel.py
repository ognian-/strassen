"""Deep exploration: how gadget overlaps interplay with the cancellation budget.

Picture (from the user):
  - 7 Strassen gadgets are 7 bilinear-form multiplications.
  - Each gadget's u.v block BUNDLES |supp u|*|supp v| elementary A.B products
    ("corners"): a square gadget bundles 4, a triangle bundles 2.
  - Total corners = 20, computed with only 7 multiplications.
  - 8 corners are the goal (matrix-mult tensor); 12 are junk that must cancel.
  - Cancellation is enforced by SIGNED overlap: two gadgets sharing a junk cell
    must land with opposite signs there. The sign of a cell factors as
    sign(u[a]) * sign(v[b]) * sign(w[c])  (rank-1 sign tensor per gadget).
This script makes all of that explicit and counts the budget.
"""

from collections import Counter, defaultdict
from itertools import combinations

# ---------------------------------------------------------------------------
# The 7 Strassen gadgets, copied verbatim from theory2_exact._strassen_key_rows
# (the cap-2 chart representative).  Each gadget = (A-support, B-support, C-support).
GADGETS = [
    (("A11", "A22"), ("B11", "B22"), ("C11", "C22")),  # 0  square  (222) seed
    (("A21", "A22"), ("B11",),       ("C21", "C22")),  # 1  triangle (212)
    (("A11",),       ("B12", "B22"), ("C12", "C22")),  # 2  triangle (122)
    (("A22",),       ("B11", "B21"), ("C11", "C21")),  # 3  triangle (122)
    (("A11", "A12"), ("B22",),       ("C11", "C12")),  # 4  triangle (212)
    (("A11", "A21"), ("B11", "B12"), ("C22",)),        # 5  square  (221)
    (("A12", "A22"), ("B21", "B22"), ("C11",)),        # 6  square  (221)
]

# Goal = matrix-mult tensor sum_{i,j,k} A_{ij} B_{jk} C_{ik}, 8 cells.
# (the dual/output index is C_{ik}, NOT C_{ki}: (AB)_{ik}=sum_j A_{ij}B_{jk})
GOAL = set()
for i in (1, 2):
    for j in (1, 2):
        for k in (1, 2):
            GOAL.add((f"A{i}{j}", f"B{j}{k}", f"C{i}{k}"))
GOAL_NAMES = {("A11","B11","C11"),("A11","B12","C12"),("A12","B21","C11"),
              ("A12","B22","C12"),("A21","B11","C21"),("A21","B12","C22"),
              ("A22","B21","C21"),("A22","B22","C22")}
assert GOAL == GOAL_NAMES

def box_cells(g):
    a, b, c = g
    return {(x, y, z) for x in a for y in b for z in c}

def ab_corners(g):
    a, b, _ = g
    return {(x, y) for x in a for y in b}

# ---------------------------------------------------------------------------
print("=" * 70)
print("1. PER-GADGET BOOKKEEPING")
print("=" * 70)
print(f"{'gid':>3} {'type':>9} {'profile':>7} {'boxwt':>5} {'corners':>7} "
      f"{'goal_cells':>10} {'junk_cells':>10}")
tot_box = tot_corners = tot_goal = tot_junk = 0
gadget_boxes = []
for i, g in enumerate(GADGETS):
    cells = box_cells(g)
    corners = ab_corners(g)
    gcells = cells & GOAL
    jcells = cells - GOAL
    typ = "square" if len(g[0]) >= 2 and len(g[1]) >= 2 else "triangle"
    prof = f"{len(g[0])}{len(g[1])}{len(g[2])}"
    tot_box += len(cells); tot_corners += len(corners)
    tot_goal += len(gcells); tot_junk += len(jcells)
    gadget_boxes.append(cells)
    print(f"{i:>3} {typ:>9} {prof:>7} {len(cells):>5} {len(corners):>7} "
          f"{len(gcells):>10} {len(jcells):>10}")
print(f"{'TOT':>3} {'':>9} {'':>7} {tot_box:>5} {tot_corners:>7} "
      f"{tot_goal:>10} {tot_junk:>10}")

# ---------------------------------------------------------------------------
print()
print("=" * 70)
print("2. THE (A,B)-CORNER PICTURE  (the '20 multiplications' framing)")
print("=" * 70)
all_corners = Counter()         # corner -> gadgets covering it
corner_goal = set()
for i, g in enumerate(GADGETS):
    for c in ab_corners(g):
        all_corners[c] += 1
# a corner (A_{ij}, B_{jk}) is 'goal-aligned' iff there is a k with it on the goal
goal_ab = {(a, b) for (a, b, c) in GOAL}
print(f"distinct (A,B) corners touched: {len(all_corners)}")
print(f"goal-aligned (A,B) corners     : {len(goal_ab)}")
mult = sum(all_corners.values())
print(f"corner incidences with multiplicity: {mult}  (= the '20 multiplications')")
goal_corner_inc = sum(n for c, n in all_corners.items() if c in goal_ab)
junk_corner_inc = mult - goal_corner_inc
print(f"  goal-corner incidences : {goal_corner_inc}")
print(f"  junk-corner incidences : {junk_corner_inc}  (must cancel)")
print()
print("corner multiplicity histogram:", dict(Counter(all_corners.values())))

# ---------------------------------------------------------------------------
print()
print("=" * 70)
print("3. THE 3D OVERLAP GRAPH  (where cancellation actually happens)")
print("=" * 70)
# For every cell, which gadgets cover it?
cell_to_gadgets = defaultdict(list)
for i, cells in enumerate(gadget_boxes):
    for cell in cells:
        cell_to_gadgets[cell].append(i)
cover_hist = Counter(len(v) for v in cell_to_gadgets.values())
print("cell coverage histogram {#gadgets: #cells}:", dict(sorted(cover_hist.items())))
# partition by goal/junk
goal_cov = Counter(); junk_cov = Counter()
for cell, gs in cell_to_gadgets.items():
    (goal_cov if cell in GOAL else junk_cov)[len(gs)] += 1
print("  goal-cell coverage hist :", dict(sorted(goal_cov.items())))
print("  junk-cell coverage hist :", dict(sorted(junk_cov.items())))
print()
print("CANCELLATION SITES (junk cells covered by >=2 gadgets):")
cancel_sites = [(cell, gs) for cell, gs in cell_to_gadgets.items()
                if cell not in GOAL and len(gs) >= 2]
print(f"  {len(cancel_sites)} junk cells with multiplicity >=2")
cancel_hist = Counter(len(gs) for _, gs in cancel_sites)
print("  multiplicity histogram  :", dict(sorted(cancel_hist.items())))

# overlap graph: edge (i,j) weighted by # shared junk cells
print()
print("PAIRWISE JUNK-OVERLAP (gadget i, gadget j): # shared junk cells")
overlap = Counter()
for cell, gs in cell_to_gadgets.items():
    if cell in GOAL:
        continue
    for i, j in combinations(gs, 2):
        overlap[(i, j)] += 1
for (i, j), w in sorted(overlap.items()):
    print(f"    ({i},{j}): {w}")
print(f"  total overlap edges: {len(overlap)}; total shared-junk mass: {sum(overlap.values())}")

# also goal-overlap (goal cells shared by multiple gadgets -> must sum to 1)
print()
print("PAIRWISE GOAL-OVERLAP (cells that must sum to 1, not cancel):")
goverlap = Counter()
for cell, gs in cell_to_gadgets.items():
    if cell not in GOAL:
        continue
    for i, j in combinations(gs, 2):
        goverlap[(i, j)] += 1
print(f"  {sum(1 for v in cell_to_gadgets.values() if len(v)>=2 and True)} cells shared")
for (i, j), w in sorted(goverlap.items()):
    print(f"    ({i},{j}): {w}")

# ---------------------------------------------------------------------------
print()
print("=" * 70)
print("4. SIGN-FACTOR STRUCTURE per gadget (rank-1 sign tensor)")
print("=" * 70)
print("Cell sign in gadget i = sA[a]*sB[b]*sC[c], three independent +/- vectors.")
print("A subtraction on ONE factor entry flips a WHOLE slice:")
print("  flip sA[a]  ->  flips |supp B|*|supp C| cells of gadget i at once.")
print()
for i, g in enumerate(GADGETS):
    a, b, c = g
    sliceB = len(b) * len(c)   # cells flipped by one A-factor sign flip
    sliceA = len(a) * len(c)
    sliceC = len(a) * len(b)
    print(f"  gadget {i}: one sign-flip on A-entry covers {sliceB} cells, "
          f"B-entry {sliceA}, C-entry {sliceC}; "
          f"box has {len(a)*len(b)*len(c)} cells")
