#!/usr/bin/env python3
"""
lift_check.py -- the GF(2) -> Q/classical validity gate (correction #11).

All search in this project is over GF(2): a "solution" is a SET of gadgets whose
masks XOR to the goal.  That is a PARITY identity, not a tensor identity.  Over Q
the same support set is a valid rank-r algorithm ONLY IF there exist signed
linear forms (with those supports) and scalars whose rank-1 tensors sum to the
goal tensor <n,n,n>.  Signs are essential: e.g. Strassen's M5 contributes -1 to
C11 but +1 to C12, which a single per-gadget scalar cannot represent.

This file provides:
  * uniform_sign_lift(indices)  -- the naive "all +1" lift over Q.  For the
        GF(2) Strassen support it is INCONSISTENT (the gate fires): demonstrated.
  * signed_identity(signed_gadgets) -- verifies a fully-signed decomposition
        against the goal tensor over Z.  For Strassen's authoritative signs it
        PASSES (reproduces strassen_cube.py's [Comp] tensor identity).
  * verdict: a GF(2) coset leader is only SUPPORT; the classical gate is a
        separate signed solve.  Mandatory post-check for any U3 GF(2) hit.

Position indexing matches gadget_universe.build_universe exactly
(per-side index i*n+j, N2=n*n) and is self-checked against masks[].
"""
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


def signed_tensor(alpha, beta, gamma):
    """alpha,beta,gamma: dict (i,j)->sign (+/-1).  Returns {pos: int} tensor."""
    T = {}
    for a, sa in alpha.items():
        for b, sb in beta.items():
            for c, sc in gamma.items():
                p = pos(a, b, c)
                T[p] = T.get(p, 0) + sa * sb * sc
    return T


def sum_tensor(list_of_tensors):
    S = {}
    for T in list_of_tensors:
        for p, v in T.items():
            S[p] = S.get(p, 0) + v
    return S


def verify_identity(signed_gadgets):
    """signed_gadgets: list of (alpha,beta,gamma) signed-form dicts.  Over Z."""
    T = sum_tensor([signed_tensor(a, b, c) for a, b, c in signed_gadgets])
    keys = set(T) | set(GOAL_T)
    return all(T.get(p, 0) == GOAL_T.get(p, 0) for p in keys), sum(1 for v in T.values() if v)


# ---- self-check: an unsigned (all +1) gadget's tensor support == masks[g] ----
def allplus(side_set):
    return {t: 1 for t in side_set}


g0 = naive[0]
fa, fb, fc = gadgets[g0]
sup = set(signed_tensor(allplus(fa), allplus(fb), allplus(fc)))
bitmask = set((masks[g0] >> b) & 1 for b in range(64))  # placeholder
mask_bits = {b for b in range(64) if (masks[g0] >> b) & 1}
assert sup == mask_bits, "position indexing does not match masks[] -- fix pos()"
print("self-check: unsigned tensor support == masks[g] for a singleton:", sup == mask_bits)

print("=" * 74)
print("CORRECTION #11: GF(2) -> Q lift gate")
print("=" * 74)

# ---------------------------------------------------------------- naive uniform lift
def uniform_sign_lift(indices):
    """Solve sum_g c_g * (all-+1 box product of g) == goal over Q.
    Linear system: dimT equations, |indices| unknowns c_g.  Returns (consistent, coeffs)."""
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


# locate the 7 Strassen gadgets by named key (same as uniform_search.strassen_keys)
def to_named(g):
    def side(fs, L): return frozenset(f"{L}{i+1}{j+1}" for (i, j) in fs)
    fa, fb, fc = g
    return (side(fa, "A"), side(fb, "B"), side(fc, "C"))


named = [to_named(g) for g in gadgets]
n2i = {k: i for i, k in enumerate(named)}
from uniform_search import strassen_keys
stras_idx = [n2i[k] for k in strassen_keys()]

print("\n--- naive uniform-sign lift of the GF(2) Strassen support ---")
cons, coeffs, rnk = uniform_sign_lift(stras_idx)
print(f"system rank {rnk}/7; consistent over Q: {cons}")
print("=> a GF(2) solution's support does NOT lift with uniform per-gadget signs.")
print("   Within-gadget sign variation is REQUIRED (M5 is -1 at C11, +1 at C12).")
print("   This is exactly correction #11's warning: GF(2) parity != classical rank.")

# ---------------------------------------------------------------- signed lift (authoritative)
# Authoritative Strassen signs, transcribed from strassen_cube.py GADGETS (lines
# 127-133).  Labels Aij -> (i-1,j-1).  Verified [Comp] there; re-checked here.
L = {"11": (0, 0), "12": (0, 1), "21": (1, 0), "22": (1, 1)}
SG = [
    ({L["11"]: 1, L["22"]: 1}, {L["11"]: 1, L["22"]: 1}, {L["11"]: 1, L["22"]: 1}),   # M1
    ({L["21"]: 1, L["22"]: 1}, {L["11"]: 1},            {L["21"]: 1, L["22"]: -1}),    # M2
    ({L["11"]: 1},            {L["12"]: 1, L["22"]: -1}, {L["12"]: 1, L["22"]: 1}),    # M3
    ({L["22"]: 1},            {L["21"]: 1, L["11"]: -1}, {L["11"]: 1, L["21"]: 1}),    # M4
    ({L["11"]: 1, L["12"]: 1}, {L["22"]: 1},            {L["11"]: -1, L["12"]: 1}),    # M5
    ({L["21"]: 1, L["11"]: -1}, {L["11"]: 1, L["12"]: 1}, {L["22"]: 1}),               # M6
    ({L["12"]: 1, L["22"]: -1}, {L["21"]: 1, L["22"]: 1}, {L["11"]: 1}),               # M7
]
print("\n--- signed lift (authoritative Strassen signs) ---")
ok, nnz = verify_identity(SG)
print(f"tensor identity over Z: {ok}  ({nnz} nonzero entries; goal has 8)")
print("=> with within-gadget signs solved, the GF(2) support DOES lift to a valid")
print("   classical rank-7 algorithm (reproduces strassen_cube.py [Comp]).")

print("\n--- VERDICT ---")
print("The lift (signed solve over Q) is the mandatory classical-validity gate. A")
print("GF(2) coset leader supplies only the support; without a consistent sign")
print("assignment it certifies NOTHING classically (uniform lift is inconsistent).")
print("For U2 the signs are known; for a hypothetical U3 GF(2) hit at weight 22,")
print("this signed solve is the step that turns a parity identity into a theorem.")
