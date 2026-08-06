#!/usr/bin/env python3
"""
verify_review.py -- independently reproduce the review's empirical claims about
facet (a) and facet (b) point 3, against the U2 universe from uniform_search.py.

Claims under test:
  (a1) weight-2 syzygies = 0  (eps injective on U2)
  (a2) weight-3 syzygies = 3000
  (a3) weight-4 syzygies = 31500
  (a4) span(wt<=4 syzygies) = full 936-dim kernel
  (b3) rank(gadget span) = 64  =>  ker eps* = 0  (harmonic-to-reachability = 0)
"""
import itertools
from uniform_search import build_universe, bit_lists

gadgets, masks, goal, naive, FA, FB, FC = build_universe(2, cap=2)
N = len(masks)
print(f"U2: |U| = {N} gadgets, tensor dim = 64")

# --- (a1) injectivity of eps --------------------------------------------------
seen = {}
injective = True
for g in range(N):
    if masks[g] in seen:
        injective = False
        print(f"  COLLISION: gadget {seen[masks[g]]} and {g} share mask")
        break
    seen[masks[g]] = g
w2 = 0 if injective else None
print(f"(a1) eps injective on U2: {injective}  =>  weight-2 syzygies = {w2}")

# index masks for fast lookup
mask_to_g = {masks[g]: g for g in range(N)}

# --- (a2) weight-3 syzygies: eps(g1)^eps(g2) = eps(g3), all distinct ----------
pairs_by_xor = {}   # xor -> list of (a,b) unordered pairs a<b
for a in range(N):
    ma = masks[a]
    for b in range(a + 1, N):
        x = ma ^ masks[b]
        pairs_by_xor.setdefault(x, []).append((a, b))

w3 = 0
w3_examples = []
for x, prs in pairs_by_xor.items():
    if x in mask_to_g:                    # x is itself a gadget mask
        c = mask_to_g[x]
        for (a, b) in prs:
            if c != a and c != b:         # three distinct gadgets
                w3 += 1
                if len(w3_examples) < 3:
                    w3_examples.append((a, b, c))
print(f"(a2) weight-3 syzygies = {w3}   (review claims 3000)")
for a, b, c in w3_examples:
    print(f"      e.g. gadgets {a},{b},{c}: {gadgets[a]} {gadgets[b]} {gadgets[c]}")

# --- (a3) weight-4 syzygies: a^b^c^d = 0, all distinct -----------------------
# MITM: unordered pair {a,b} with xor x  meets unordered pair {c,d} with same x,
# disjoint. Each unordered quartet {a,b,c,d} is counted once if we require
# a = min and pair up (a,b)<(c,d) by the two smallest-partner rule.
from collections import defaultdict
w4 = 0
for x, prs in pairs_by_xor.items():
    k = len(prs)
    if k < 2:
        continue
    # count unordered pairs of disjoint pairs
    for i in range(k):
        a, b = prs[i]
        sa = {a, b}
        for j in range(i + 1, k):
            c, d = prs[j]
            if a not in (c, d) and b not in (c, d):
                w4 += 1
print(f"(a3) weight-4 syzygies = {w4}   (review claims 31500)")

# --- (a4) span(wt<=4 syzygies) vs full kernel --------------------------------
# build syzygy incidence vectors (length N, GF(2)) for wt in {3,4}
def rows_gf2_rank(vecs, nbits):
    # vecs: list of python ints (bit j = gadget j). Gaussian elimination.
    basis = {}
    for v in vecs:
        x = v
        while x:
            hb = x.bit_length() - 1
            if hb in basis:
                x ^= basis[hb]
            else:
                basis[hb] = x
                break
    return len(basis)

syz_vecs = []
# weight 3
for x, prs in pairs_by_xor.items():
    if x in mask_to_g:
        c = mask_to_g[x]
        for (a, b) in prs:
            if c != a and c != b:
                syz_vecs.append((1 << a) | (1 << b) | (1 << c))
# weight 4
for x, prs in pairs_by_xor.items():
    k = len(prs)
    if k < 2:
        continue
    for i in range(k):
        a, b = prs[i]
        for j in range(i + 1, k):
            c, d = prs[j]
            if a not in (c, d) and b not in (c, d):
                syz_vecs.append((1 << a) | (1 << b) | (1 << c) | (1 << d))

rank_short = rows_gf2_rank(syz_vecs, N)

# full kernel dim: rank of the 64 x N coordinate matrix
coord_rows = []
for e in range(64):
    r = 0
    for g in range(N):
        if (masks[g] >> e) & 1:
            r |= 1 << g
    coord_rows.append(r)
rank_span = rows_gf2_rank(coord_rows, N)
ker_dim = N - rank_span
print(f"(a4) rank(gadget span) = {rank_span}/64 ;  full kernel dim = {ker_dim}")
print(f"     span(wt<=4 syzygies) = {rank_short}  (review claims = {ker_dim}, i.e. full)")
print(f"     short syzygies span whole kernel: {rank_short == ker_dim}")

# --- (b3) ker eps* = 0 --------------------------------------------------------
# eps* : T* -> gadget-dual. ker eps* = (im eps)^\perp. im eps = gadget span.
# rank_span = dim im eps = 64 = dim T  =>  ker eps* = 0.
print(f"(b3) dim im eps = {rank_span}, dim T = 64  =>  ker eps* dim = {64 - rank_span}")
print(f"     harmonic-to-reachability component is identically zero: {rank_span == 64}")
