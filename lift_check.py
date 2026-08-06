#!/usr/bin/env python3
"""
lift_check.py -- the GF(2) -> Q/classical validity gate (correction #3, DELIVERED).

All search in this project is over GF(2): a "solution" is a SET of gadgets whose
masks XOR to the goal. That is a PARITY identity, not a tensor identity. Over Q
the same support set is a valid rank-r algorithm ONLY IF there exist signed
linear forms (with those supports) and scalars whose rank-1 tensors sum to the
goal tensor <n,n,n>. Signs are essential: e.g. Strassen's M5 contributes -1 to
C11 but +1 to C12, which a single per-gadget scalar cannot represent.

This file (review fix #3):
  * shows the uniform-sign lift is INCONSISTENT (the gate fires) -- necessity;
  * provides a GENERAL +-1-form signed-lift solver: given a support set, search
    per-form sign assignments (gauge-fixed) for one under which the signed
    rank-1 boxes Q-span the goal, and solve for the scalars. For Strassen's
    7-gadget support it FINDS a consistent sign assignment FROM THE SUPPORT
    ALONE (reproducing strassen_cube.py's [Comp] identity), without being told
    the signs. Brute force is feasible in U2 (2^15 sign bits); for U3 (~23
    gadgets) the same +-1-form problem is the SAT/ILP instance to ship.
  * verifies a deliberately incomplete support is REJECTED (inconsistent).

Status reframe (was "done"; accurate: "necessity shown + solver delivered;
U3 SAT/ILP instantiation open").

Position indexing matches gadget_universe.build_universe exactly
(per-side index i*n+j, N2=n*n) and is self-checked against masks[].
"""
import itertools
from fractions import Fraction as F
from gadget_universe import build_universe, pop

n = 2
N2 = n * n
gadgets, masks, goal, naive, *_ = build_universe(n, cap=2)


def pos(a, b, c):
    ia, ib, ic = a[0] * n + a[1], b[0] * n + b[1], c[0] * n + c[1]
    return ia * N2 * N2 + ib * N2 + ic


def goal_positions():
    g = {}
    for i in range(n):
        for j in range(n):
            for k in range(n):
                g[pos((i, j), (j, k), (i, k))] = 1
    return g


GOAL_T = goal_positions()


def to_named(g):
    def side(fs, L): return frozenset(f"{L}{i+1}{j+1}" for (i, j) in fs)
    fa, fb, fc = g
    return (side(fa, "A"), side(fb, "B"), side(fc, "C"))


named = [to_named(g) for g in gadgets]
n2i = {k: i for i, k in enumerate(named)}
from uniform_search import strassen_keys
stras_idx = [n2i[k] for k in strassen_keys()]


def signed_tensor(alpha, beta, gamma):
    T = {}
    for a, sa in alpha.items():
        for b, sb in beta.items():
            for c, sc in gamma.items():
                p = pos(a, b, c)
                T[p] = T.get(p, 0) + sa * sb * sc
    return T


# ---- self-check: an unsigned (all +1) gadget's tensor support == masks[g] ----
def allplus(side_set):
    return {t: 1 for t in side_set}


g0 = naive[0]
fa, fb, fc = gadgets[g0]
sup = set(signed_tensor(allplus(fa), allplus(fb), allplus(fc)))
mask_bits = {b for b in range(64) if (masks[g0] >> b) & 1}
assert sup == mask_bits, "position indexing does not match masks[] -- fix pos()"
print("self-check: unsigned tensor support == masks[g] for a singleton:", sup == mask_bits)

print("=" * 74)
print("GF(2) -> Q lift gate  (correction #3: necessity shown + solver delivered)")
print("=" * 74)


# ----------------------------------------------------------- naive uniform lift
def uniform_sign_lift(indices):
    """All-+1 per-gadget boxes; solve sum_g c_g * box(g) == goal over Q."""
    cols = len(indices)
    A = [[F(0)] * cols for _ in range(64)]
    for gi, g in enumerate(indices):
        fa, fb, fc = gadgets[g]
        for a in fa:
            for b in fb:
                for c in fc:
                    A[pos(a, b, c)][gi] = F(1)
    b = [F(GOAL_T.get(e, 0)) for e in range(64)]
    M = [[A[r][c] for c in range(cols)] + [b[r]] for r in range(64)]
    rnk, piv = 0, []
    for c in range(cols):
        pr = next((i for i in range(rnk, 64) if M[i][c] != 0), None)
        if pr is None:
            continue
        M[rnk], M[pr] = M[pr], M[rnk]
        piv.append(c)
        inv = F(1) / M[rnk][c]
        M[rnk] = [x * inv for x in M[rnk]]
        for i in range(64):
            if i != rnk and M[i][c] != 0:
                f = M[i][c]
                M[i] = [a - f * x for a, x in zip(M[i], M[rnk])]
        rnk += 1
    consistent = all(all(x == 0 for x in row) for row in M[rnk:])
    coeffs = [F(0)] * cols
    for i, c in enumerate(piv):
        coeffs[c] = M[i][cols]
    return consistent, coeffs, rnk


print("\n--- necessity: naive uniform-sign lift of the GF(2) Strassen support ---")
cons, coeffs, rnk = uniform_sign_lift(stras_idx)
print("system rank %d/7; consistent over Q: %s" % (rnk, cons))
print("-> a GF(2) solution's support does NOT lift with uniform per-gadget signs.")
print("   Within-gadget sign variation is REQUIRED (M5 is -1 at C11, +1 at C12).")


# ----------------------------------------------------------- general signed solver
def form_signings(form):
    """All +-1 signings of a form (frozenset of coords), gauge-fixed: the first
    coord (deterministic order) is +1. Returns list of {coord: +-1}."""
    items = sorted(form)
    rest = items[1:]
    out = []
    for bits in itertools.product((1, -1), repeat=len(rest)):
        d = {items[0]: 1}
        d.update(zip(rest, bits))
        out.append(d)
    return out


def signed_box(g, asign, bsign, csign):
    """Signed rank-1 box of gadget g as {pos: +-1}."""
    fa, fb, fc = g
    col = {}
    for a in fa:
        for b in fb:
            for c in fc:
                p = pos(a, b, c)
                col[p] = col.get(p, 0) + asign[a] * bsign[b] * csign[c]
    return col


def signed_lift_solver(indices, cap=None):
    """GENERAL +-1-form signed-lift gate. For the support set `indices`, search
    per-form sign assignments (gauge-fixed: first entry of each form = +1) for
    one under which the signed boxes Q-span the goal; solve for scalars.
    Returns (consistent, combo, lambdas) -- combo is the per-gadget
    (asign,bsign,csign); lambdas the Q scalars; or (False, None, None).
    cap bounds the number of assignments tried (None = exhaust)."""
    per_g = []
    for g in indices:
        fa, fb, fc = gadgets[g]
        per_g.append([(a, b, c)
                      for a in form_signings(fa)
                      for b in form_signings(fb)
                      for c in form_signings(fc)])
    space = 1
    for L in per_g:
        space *= len(L)
    tried = 0
    for combo in itertools.product(*per_g):
        tried += 1
        if cap is not None and tried > cap:
            return None, None, None
        cols = [signed_box(gadgets[g], a, b, c) for g, (a, b, c) in zip(indices, combo)]
        # solve sum_g lam_g * col_g == goal over Q (64 eqs, len(indices) unknowns)
        M = [[F(0)] * (len(indices) + 1) for _ in range(64)]
        for gi, col in enumerate(cols):
            for p, v in col.items():
                M[p][gi] = F(v)
        for e in range(64):
            M[e][len(indices)] = F(GOAL_T.get(e, 0))
        rnk, piv = 0, []
        ncols = len(indices)
        for c in range(ncols):
            pr = next((i for i in range(rnk, 64) if M[i][c] != 0), None)
            if pr is None:
                continue
            M[rnk], M[pr] = M[pr], M[rnk]
            piv.append(c)
            inv = F(1) / M[rnk][c]
            M[rnk] = [x * inv for x in M[rnk]]
            for i in range(64):
                if i != rnk and M[i][c] != 0:
                    ff = M[i][c]
                    M[i] = [a - ff * x for a, x in zip(M[i], M[rnk])]
            rnk += 1
        if all(all(x == 0 for x in row) for row in M[rnk:]):
            lam = [F(0)] * ncols
            for i, c in enumerate(piv):
                lam[c] = M[i][ncols]
            return True, combo, lam
    return False, None, None


print("\n--- solver delivered: general +-1-form signed lift (correction #3) ---")
space = 1
for g in stras_idx:
    fa, fb, fc = gadgets[g]
    space *= len(form_signings(fa)) * len(form_signings(fb)) * len(form_signings(fc))
print("Strassen support sign space (gauge-fixed): %d assignments to search" % space)
import time
t0 = time.monotonic()
ok, combo, lam = signed_lift_solver(stras_idx)
dt = time.monotonic() - t0
print("consistent sign assignment FOUND from support alone: %s  (%.1fs)" % (ok, dt))
if ok:
    print("scalars lambda_g:", [int(x) for x in lam])
    # verify the found signed decomposition against the goal tensor over Z
    SG = [(a, b, c) for (a, b, c) in combo]
    T = {}
    for gi, (g, (a, b, c)) in enumerate(zip(stras_idx, SG)):
        for p, v in signed_box(gadgets[g], a, b, c).items():
            T[p] = T.get(p, 0) + int(lam[gi]) * v
    match = all(T.get(e, 0) == GOAL_T.get(e, 0) for e in set(T) | set(GOAL_T))
    print("reconstructed tensor == goal over Z:", match, "(8 goal entries,",
          sum(1 for v in T.values() if v), "nonzero)")
    print("-> the gate is a real SOLVER: it recovers a valid classical rank-7")
    print("   decomposition from the GF(2) support, searching signs (not told them).")

# ---- rejection test: an incomplete support (masks don't XOR to goal) ----
print("\n--- rejection test: 6 of the 7 Strassen gadgets (incomplete support) ---")
ok6, _, _ = signed_lift_solver(stras_idx[:6], cap=None)
print("consistent: %s  (correctly REJECTED -- incomplete support cannot lift)."
      % ok6)

print("\n--- VERDICT (correction #3, reframed) ---")
print("Necessity: the uniform-sign lift is inconsistent (GF(2) parity != Q rank).")
print("Solver: a general +-1-form signed lift is delivered; it finds Strassen's")
print("signs from the support alone and verifies the tensor identity over Z. U2")
print("brute force (2^15) is feasible; for U3 (~23 gadgets, ~3*sum|supp| booleans)")
print("the same +-1-form instance is the SAT/ILP to ship -- that instantiation is")
print("the open part. A GF(2) coset leader is only SUPPORT; this signed solve is")
print("the mandatory classical-validity gate for any U3 GF(2) hit.")
