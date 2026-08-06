#!/usr/bin/env python3
"""
hub_uniform.py -- Strassen in the uniform 3-cell theory.

Every cell of the old layered model (product edge, sum wire, fan, gadget) is a
single kind of object: a rank-1 gadget (alpha, beta, gamma) of linear forms over
the HOMOGENIZED space (entries + constant '1' + shared hub pool).

  * multiplicative gadget: alpha, beta nonconstant            -> costs 1 mult
  * linear gadget (alpha, 1, h): the degenerate repair cells; they are
    WITNESSES defining hub h := alpha. They vanish under simplification:
    hub-collapse substitutes them into the multiplicative gadgets.

Check: resolving all hubs out of the 7 multiplicative gadgets yields flat
rank-1 forms whose expansions sum EXACTLY to the goal tensor <2,2,2>, with the
classical cost accounting falling out: 7 mults, 10 wire-adds, 8 output-adds.
"""

ENTRIES_A = ("A11", "A12", "A21", "A22")
ENTRIES_B = ("B11", "B12", "B21", "B22")
ONE = "1"

# --- linear gadgets (repairs): hub definitions, typed by the side they feed ---
# h := form          feeds side A or B
HUBS = {
    "sA_M1": ("A", {"A11": 1, "A22": 1}),
    "sB_M1": ("B", {"B11": 1, "B22": 1}),
    "sA_M2": ("A", {"A21": 1, "A22": 1}),
    "sB_M3": ("B", {"B12": 1, "B22": -1}),
    "sB_M4": ("B", {"B21": 1, "B11": -1}),
    "sA_M5": ("A", {"A11": 1, "A12": 1}),
    "sA_M6": ("A", {"A21": 1, "A11": -1}),
    "sB_M6": ("B", {"B11": 1, "B12": 1}),
    "sA_M7": ("A", {"A12": 1, "A22": -1}),
    "sB_M7": ("B", {"B21": 1, "B22": 1}),
}

# --- the 7 multiplicative gadgets, written with hub vertices ---
GADGETS = [
    ({"sA_M1": 1}, {"sB_M1": 1}, {"C11": 1, "C22": 1}),   # M1
    ({"sA_M2": 1}, {"B11": 1},   {"C21": 1, "C22": -1}),  # M2
    ({"A11": 1},     {"sB_M3": 1},{"C12": 1, "C22": 1}),  # M3
    ({"A22": 1},     {"sB_M4": 1},{"C11": 1, "C21": 1}),  # M4
    ({"sA_M5": 1}, {"B22": 1},   {"C11": -1, "C12": 1}),  # M5
    ({"sA_M6": 1}, {"sB_M6": 1}, {"C22": 1}),             # M6
    ({"sA_M7": 1}, {"sB_M7": 1}, {"C11": 1}),             # M7
]

def resolve(form, side):
    """substitute hub vertices by their linear-gadget witnesses, recursively."""
    out = {}
    for name, v in form.items():
        if name in HUBS:
            hside, hform = HUBS[name]
            assert hside == side, f"hub {name} typed {hside}, used on side {side}!"
            sub = resolve(hform, side)
            for e, w in sub.items():
                out[e] = out.get(e, 0) + v * w
        else:
            out[name] = out.get(name, 0) + v
    return {k: v for k, v in out.items() if v}

print("=" * 72)
print("(1) HUB-COLLAPSE ('undo temporary vertices'): the 7 resolved gadgets")
print("=" * 72)
flat = []
for fa, fb, fc in GADGETS:
    ra, rb, rc = resolve(fa, "A"), resolve(fb, "B"), resolve(fc, "C")
    hubfree = all(n[0] == "A" for n in ra) and all(n[0] == "B" for n in rb) \
              and all(n[0] == "C" for n in rc)
    assert hubfree
    flat.append((ra, rb, rc))
    s = lambda f: "(" + " ".join(f"{v:+d}{k}" for k, v in sorted(f.items())) + ")"
    print(f"  {s(ra):<24} x {s(rb):<24} -> {s(rc)}")

print()
print("=" * 72)
print("(2) EXPANSION EQUALS THE GOAL TENSOR EXACTLY")
print("=" * 72)
T = {}
for fa, fb, fc in flat:
    for a, va in fa.items():
        for b, vb in fb.items():
            for c, vc in fc.items():
                T[(a, b, c)] = T.get((a, b, c), 0) + va * vb * vc
T = {k: v for k, v in T.items() if v}
GOAL = {}
for i in (1, 2):
    for j in (1, 2):
        for k in (1, 2):
            GOAL[(f"A{i}{j}", f"B{j}{k}", f"C{i}{k}")] = 1
n_terms = sum(len(a) * len(b) * len(c) for a, b, c in flat)
print(f"expansion terms: {n_terms} -> after cancellation: {len(T)}")
print("equals <2,2,2>: ", T == GOAL)

print()
print("=" * 72)
print("(3) THE TWO COST FILTRATIONS READ OFF THE SAME UNIFORM OBJECT")
print("=" * 72)
mults = len(GADGETS)
wire_adds = len(HUBS)                                    # sum-wire linear gadgets
out_inc = sum(len(fc) for _, _, fc in GADGETS)           # gadget->C incidences
out_adds = out_inc - 4                                   # 4 C-entries each receive >
print(f"multiplicative gadgets: {mults}")
print(f"linear (wire) gadgets:  {wire_adds}")
print(f"output additions (gamma incidences - #C entries): {out_adds}")
print(f"classical count check:  {mults} multiplications, {wire_adds + out_adds} additions  (7 / 18)")

print()
print("=" * 72)
print("(4) TYPE TAXONOMY (all cells = 3-cell gadgets by support sizes)")
print("=" * 72)
from collections import Counter
types = Counter((len(a), len(b), len(c)) for a, b, c in flat)
for t, cnt in sorted(types.items()):
    print(f"  type {t}: x{cnt}")
print("naive products are type (1,1,1); a reusable edge is any gamma-support>1 type")
