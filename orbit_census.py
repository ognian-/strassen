#!/usr/bin/env python3
"""
orbit_census.py -- Step 9 (plan-2.md): the Level-3 orbit census engine.

Plan sec.5/(4): permutation-group actions are "the quotient that makes the
knot invariants into an invariant" -- classification = orbit enumeration of
the goal-covering gadgets under the combinatorial isotropy. This script is
that enumeration:

  G  = the cube symmetries that ACT ON the typed (A,B,C) universe. NOT all 48
       octahedral symmetries do: a cube symmetry permutes the 8 vertices, but
       only those preserving the {typeA,typeB} bipartition induce a consistent
       C-entry map, i.e. preserve the naive labeled set. [Comp] here: exactly
       16 of the 48 survive (bipartition-preserving == naive-preserving ==
       goal-preserving coincide). This is de Groote's combinatorial isotropy
       subgroup; the plan's "48" counts the full octahedral group, only 16 of
       which act on the typed universe. The 4 enumerated tight-cover Strassen
       leaders are 1 orbit under it [Comp] (theory sec.9.1).

Deliverables:
  A. GROUP -- build G as permutations on universe indices; |G|=16 [Comp].
  B. POLYA SUBSET CENSUS -- Burnside cycle-index: #orbits of weight-w subsets
     of the 448 goal-covering gadgets (and the full 1000) for w=1..14 [Comp,
     exact]. This is the symmetry quotient of the search space.
  C. TIGHT-COVER LEADERS -- enumerate the 4 weight-7 leaders found by the
     tight-cover search and confirm they are ONE orbit under G [Comp]. This is
     not a complete enumeration of the affine-coset coefficient a_7. Exact
     valid-algorithm orbit counts need coset-Burnside with the 64-bit syndrome
     constraint (same difficulty as rank decoding).
  D. PRODUCT-ACTION POINTER -- report the k=1 base; the exact k=1..3 finite
     product-action census now lives in tower_meinardus.py.
"""
from fractions import Fraction as F

from gadget_isotropy import get_u2_isotropy
from gadget_universe import build_universe, pop
from isd_decode import decode_w7_goalsparse, stras_idx

n = 2
gadgets, masks, goal, naive, *_ = build_universe(n, cap=2)
N = len(gadgets)


# ----------------------------------------------------------- shared group G
# Import-safe construction and exact group/action checks live in
# gadget_isotropy.py; Step 14 and this level-1 census now share one interface.
G = get_u2_isotropy().gadget_permutations
print("=" * 74)
print("STEP 9 -- ORBIT CENSUS under the combinatorial isotropy G")
print("=" * 74)
print(f"universe |U| = {N} gadgets;  goal-covering: {sum(1 for m in masks if m & goal)}")
print(f"G = cube symmetries acting on the typed (A,B,C) universe: |G| = {len(G)} / 48")
print("  (bipartition-preserving == naive-preserving == goal-preserving coincide)")
print("  -> the plan's '48' is the full octahedral group; only these 16 act here.")


# ----------------------------------------------------------- Burnside / Polya
def cycle_lengths(perm, domain):
    seen = set()
    out = []
    for s in domain:
        if s in seen:
            continue
        L = 0
        x = s
        while x not in seen:
            seen.add(x)
            x = perm[x]
            L += 1
        out.append(L)
    return out


def fixed_subsets_polynomial(cyc, max_w):
    """poly[w] = # of weight-w subsets that are unions of `cyc`-cycles, w<=max_w.
    Generating function prod_cycles (1 + x^len); coefficient of x^w."""
    poly = [0] * (max_w + 1)
    poly[0] = 1
    for L in cyc:
        if L > max_w:
            continue
        for w in range(max_w, L - 1, -1):
            poly[w] += poly[w - L]
    return poly


def orbit_census_subsets(domain, max_w):
    """#orbits of weight-w subsets of `domain` under G, w=0..max_w (Burnside)."""
    tot = [0] * (max_w + 1)
    for perm in G:
        cyc = cycle_lengths(perm, domain)
        poly = fixed_subsets_polynomial(cyc, max_w)
        for w in range(max_w + 1):
            tot[w] += poly[w]
    return [t // len(G) for t in tot]


goal_cover = [g for g in range(N) if masks[g] & goal]
MAXW = 14
print("\n--- B. POLYA SUBSET CENSUS (Burnside cycle-index; exact) ---")
print(f"  #orbits of weight-w subsets, w=1..{MAXW}:")
orb_full = orbit_census_subsets(list(range(N)), MAXW)
orb_gc = orbit_census_subsets(goal_cover, MAXW)
print(f"  {'w':>3} {'subset-orbits(1000)':>20} {'subset-orbits(448 gc)':>22}")
for w in range(1, MAXW + 1):
    print(f"  {w:>3} {orb_full[w]:>20} {orb_gc[w]:>22}")
print("  (these count ALL subsets up to symmetry, valid or not.)")


# ----------------------------------------------------------- valid-algo census
def apply_perm_to_set(perm, s):
    return frozenset(perm[g] for g in s)


def orbit_of(s):
    seen = {frozenset(s)}
    front = [frozenset(s)]
    while front:
        x = front.pop()
        for perm in G:
            y = apply_perm_to_set(perm, x)
            if y not in seen:
                seen.add(y)
                front.append(y)
    return seen


print("\n--- C. ENUMERATED TIGHT-COVER LEADERS ---")
leaders = sorted((frozenset(s) for s in decode_w7_goalsparse()),
                 key=lambda s: tuple(sorted(s)))
print(f"  weight-7 tight-cover coset leaders: {len(leaders)} (uniform_search.py).")
if leaders:
    orb = orbit_of(leaders[0])
    print(f"  orbit of leader[0] under G: size {len(orb)};  == the {len(leaders)} "
          f"leaders: {orb == set(leaders)}")
    print(f"  -> these {len(leaders)} tight-cover leaders are ONE orbit under G [Comp].")
    # stabiliser size check
    stab = sum(1 for perm in G if apply_perm_to_set(perm, leaders[0]) == leaders[0])
    print(f"  stabiliser of a leader: |Stab| = {stab};  |orbit|*|Stab| = "
          f"{len(orb)}*{stab} = {len(orb) * stab} = |G| = {len(G)}.")
# also: the naive set is G-fixed (by construction); report its orbit/stab
naive_set = frozenset(naive)
orb_naive = orbit_of(naive_set)
print(f"  naive set: orbit size {len(orb_naive)} (G fixes it by definition; |Stab|=|G|).")

print("\n  HONEST GATE on complete valid-algorithm orbits:")
print("    valid algos = coset naive+S; complete weight-w counts need coset-Burnside")
print("    with the 64-bit syndrome constraint (|Fix_w(g) cap coset|), which at the")
print(f"    identity term equals the # of valid weight-w algorithms -- as hard as rank")
print(f"    decoding (coset has 2^936 elements). The subset census above (column 448-gc)")
print("    bounds the search-space quotient but is NOT the valid-algorithm count.")
print("    -> the four enumerated tight-cover w=7 leaders give one orbit [Comp];")
print("       the full w=7 coefficient and complete valid-algorithm orbits are [Open].")


# ----------------------------------------------------------- product-action pointer
print("\n--- D. PRODUCT-ACTION TOWER POINTER ---")
print("  Composition uses the product action of G^k semidirect S_k on U^k, of order")
print("  |G|^k * k!. tower_meinardus.py computes its exact finite cycle data and")
print("  arbitrary-subset orbit GFs for k=1,2,3 on both invariant base domains.")
print("  Base case k=1: |orbit| = |G|/|Stab| = "
      f"{len(G)}/{len(G) // len(orbit_of(leaders[0])) if leaders else '?'} = "
      f"{len(orbit_of(leaders[0])) if leaders else '?'} for the enumerated leaders [Comp].")
print("  The finite subset counts omit the syndrome constraint and are not")
print("  valid-algorithm counts; those remain [Open].")

print("\n--- VERDICT (Step 9) ---")
print(f"G (combinatorial isotropy, acting on the typed universe): |G| = {len(G)} [Comp].")
print("Polya subset census (exact Burnside): the table above is the symmetry quotient of")
print(f"the search space. The {len(leaders)} enumerated tight-cover weight-7 leaders form")
print("one orbit [Comp], but the full a_7 and complete valid-algorithm orbits need")
print("coset-Burnside (rank-hard) [Open]. tower_meinardus.py handles the finite")
print("syndrome-free product-action subset census.")
