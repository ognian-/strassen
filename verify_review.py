#!/usr/bin/env python3
"""
verify_review.py -- reproduce the plan-1.md sec.3.1 ground-truth table.

Uses the shared gadget_universe module so the short-syzygy enumeration is
deduplicated identically to syzygy_graph.py (unordered sets, each counted
once). Earlier versions printed role-labeled counts (wt-3 = 9000, wt-4 =
94500 = 3x the unordered counts) while their own comments targeted 3000/31500;
this version prints the deduplicated numbers.

Claims reproduced:
  (a1) eps injective on U2  ->  weight-2 syzygies = 0
  (a2) weight-3 syzygies = 3000
  (a3) weight-4 syzygies = 31500
  (a4) span(wt<=4) = full 936-dim kernel
  (b3) rank(gadget span) = 64  =>  ker eps* = 0
"""
from gadget_universe import (
    build_universe, enumerate_short_syzygies, syzygy_toggle_vectors,
    gf2_rank, pop,
)

gadgets, masks, goal, naive, FA, FB, FC = build_universe(2, cap=2)
N = len(masks)
DIMT = 64
print(f"U2: |U| = {N} gadgets, tensor dim = {DIMT}")

# (a1) injectivity
injective = len(set(masks)) == N
print(f"(a1) eps injective on U2: {injective}  =>  weight-2 syzygies = {0 if injective else '?'}")

# (a2)/(a3) deduplicated short syzygies
syz = enumerate_short_syzygies(masks, max_weight=4)
print(f"(a2) weight-3 syzygies = {len(syz[3])}   (plan: 3000)")
print(f"(a3) weight-4 syzygies = {len(syz[4])}   (plan: 31500)")

# (a4) span of short syzygies vs full kernel dim
syz_vecs = syzygy_toggle_vectors(syz[3]) + syzygy_toggle_vectors(syz[4])
span_short = gf2_rank(syz_vecs)
coord_rows = []
for e in range(DIMT):
    r = 0
    for g in range(N):
        if (masks[g] >> e) & 1:
            r |= 1 << g
    coord_rows.append(r)
rank_span = gf2_rank(coord_rows)
ker_dim = N - rank_span
print(f"(a4) rank(gadget span) = {rank_span}/{DIMT}; full kernel dim = {ker_dim}")
print(f"     span(wt<=4 syzygies) = {span_short}  (plan: {ker_dim}, i.e. full)  ->  "
      f"{span_short == ker_dim}")

# (b3) ker eps* = (im eps)^perp
print(f"(b3) dim im eps = {rank_span}, dim T = {DIMT}  =>  dim ker eps* = {DIMT - rank_span}")
print(f"     harmonic-to-reachability component identically zero: {rank_span == DIMT}")
