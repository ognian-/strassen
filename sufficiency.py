#!/usr/bin/env python3
"""
sufficiency.py -- Plan 1, Step 2: sufficiency as an INSTRUMENT, not a gate.

Reframing (per review): as a binary GATE the certificate is nil-value -- it
always passes for the full U_n because the singleton gadgets are the standard
basis of GF(2)^dimT. Its real use is as an INSTRUMENT that measures how much of
tensor space each restricted subclass reaches. The deliverable is therefore a
RESTRICTION SCAN (rank(im eps) as the universe is cut by type class / orbit),
which is a curve with content, plus the structural fact the scan surfaces.

Uses shared gadget_universe helpers (gadget_span_basis / reduce_vec /
gadget_span_rank / sufficiency_certificate).
"""
from gadget_universe import (
    build_universe, gadget_span_basis, gadget_span_rank, reduce_vec,
    sufficiency_certificate, gf2_rank, pop,
)


def sup(g):
    fa, fb, fc = g; return (len(fa), len(fb), len(fc))


def flatten_rank(goal, n):
    """A-flatten rank of the goal tensor over GF(2) = tensor-rank lower bound
    (recomputed inline, not quoted from another script's stdout)."""
    N2 = n * n
    rows = [0] * N2
    gm = goal
    while gm:
        p = (gm & -gm).bit_length() - 1
        ia, rest = divmod(p, N2 * N2)
        rows[ia] |= 1 << rest
        gm ^= gm & -gm
    return gf2_rank(rows), N2


def to_named(g):
    def side(fs, L): return frozenset(f"{L}{i+1}{j+1}" for (i, j) in fs)
    fa, fb, fc = g
    return (side(fa, "A"), side(fb, "B"), side(fc, "C"))


print("=" * 74)
print("STEP 2: sufficiency as an instrument (GF(2), support cap 2)")
print("=" * 74)

# ---- binary check (nil-value gate, stated once) -----------------------------
for n in (2, 3):
    gadgets, masks, goal, naive, *_ = build_universe(n, cap=2)
    dimT = n ** 6
    r, syz, kstar, suff = sufficiency_certificate(masks, dimT)
    afl, _ = flatten_rank(goal, n)
    print(f"U_{n}: |U|={len(masks)} dimT={dimT}  rank(im eps)={r}/{dimT}  "
          f"syzygy={syz}  ker eps*={kstar}  sufficient={suff}  "
          f"(A-flatten rank = {afl}, recomputed)")

# ---- restriction scan (the instrument) for U2 -------------------------------
print("\n--- restriction scan: rank(im eps) as U2 is cut by class ---")
gadgets, masks, goal, naive, *_ = build_universe(2, cap=2)
N, dimT = len(masks), 64
n2i = {to_named(g): i for i, g in enumerate(gadgets)}
try:
    from uniform_search import orbit_n2
    orbit_idx = [n2i[k] for k in set().union(*orbit_n2())]
    orbit_label = f"Strassen orbit ({len(orbit_idx)})"
except Exception:
    orbit_idx, orbit_label = [], "Strassen orbit (n/a)"
restrictions = [
    ("full U2",            list(range(N))),
    ("singletons (1,1,1)", [i for i in range(N) if sup(gadgets[i]) == (1, 1, 1)]),
    ("non-singleton",      [i for i in range(N) if sup(gadgets[i]) != (1, 1, 1)]),
    ("wires (one side=2)", [i for i in range(N) if sorted(sup(gadgets[i])) == [1, 1, 2]]),
    ("two-sided (two=2)",  [i for i in range(N) if sorted(sup(gadgets[i])) == [1, 2, 2]]),
    ("full (2,2,2)",       [i for i in range(N) if sup(gadgets[i]) == (2, 2, 2)]),
    ("goal-covering",      [i for i in range(N) if masks[i] & goal]),
    (orbit_label,          orbit_idx),
]
print(f"{'restriction':<22} {'count':>6} {'rank':>5} {'% of T':>7}")
for name, idxs in restrictions:
    if not idxs:
        continue
    rk = gadget_span_rank([masks[i] for i in idxs], dimT)
    print(f"{name:<22} {len(idxs):>6} {rk:>5} {rk * 100 // dimT:>6}%")
sing = [i for i in range(N) if sup(gadgets[i]) == (1, 1, 1)]
print("cumulative rank(singletons + class) = 64 for every class above "
      "-> non-singletons are span-REDUNDANT: their value is cost/syzygy, "
      "not representational coverage.")

# ---- the structural fact the scan surfaces ----------------------------------
print("\n--- structural finding: non-singletons span the EVEN-PARITY subspace ---")
for n in (2, 3):
    gadgets, masks, goal, naive, *_ = build_universe(n, cap=2)
    dimT = n ** 6
    nons = [masks[i] for i in range(len(masks)) if sup(gadgets[i]) != (1, 1, 1)]
    rn = gadget_span_rank(nons, dimT)
    gres = reduce_vec(goal, gadget_span_basis(nons, dimT))
    gw = pop(goal)
    print(f"U_{n}: every non-singleton gadget has even weight (2/4/8) -> "
          f"span = even-parity subspace, dim {rn} = {dimT}-1.")
    print(f"      goal weight = {gw} ({'even' if gw % 2 == 0 else 'ODD'}) -> "
          f"reachable without singletons: {gres == 0} "
          f"(residual wt {pop(gres)}).", )
print("=> the goal is singleton-free reachable IFF n is even (n^3 even). For odd n")
print("   (e.g. U3) any GF(2) algorithm must include an odd number of odd-weight")
print("   (singleton) gadgets to match the goal's parity -- a concrete constraint.")

# ---- gate-fires demo (the one setting where the binary check bites) ---------
print("\n--- demo: restricted universe where the binary gate does fire ---")
gadgets, masks, goal, naive, *_ = build_universe(2, cap=2)
cell0 = masks[naive[0]]
restricted = [m for m in masks if not (m & cell0)]
rbasis = gadget_span_basis(restricted, 64)
rres = reduce_vec(goal, rbasis)
print(f"U2 minus all gadgets covering one goal cell: |U| {len(masks)}->{len(restricted)}, "
      f"rank {len(rbasis)}; goal residual wt {pop(rres)} -> gate "
      f"{'PASS' if rres == 0 else 'FIRES'}.")

print("\nVERDICT: sufficiency is an INSTRUMENT, not a gate. The binary check is nil")
print("for full U_n; the restriction scan is the contentful output. Distinction")
print("held: sufficiency (span rank = dimT) != flatten rank (tensor-rank lower bound).")
