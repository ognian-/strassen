#!/usr/bin/env python3
"""
syzygy_complex.py -- audit of the "short-syzygy complex" advice: enumerate the
low-weight skeleton of S = ker(eps) in the uniform support<=2 GF(2) universe U2,

  weight-2 syzygies: mask collisions            eps(g1) = eps(g2)
  weight-3 syzygies: m1 + m2 + m3 = 0
  weight-4 syzygies: m1 + m2 = m3 + m4 (structured-collisions only)

and measure: does the short skeleton contain the algorithm-relevant syzygy
d* = Strassen - naive (weight 15), or its atoms?
Plus the Hodge-relevant datum: dim of the annihilator of the gadget span
(certificate of universe sufficiency: 0 <-> every residual is gadget-reachable).
"""

from collections import defaultdict
from uniform_search import build_universe, naive_keys2, strassen_keys

gadgets, masks, goal, naive, *_ = build_universe(2, cap=2)
N = len(gadgets)
print(f"universe |U2| = {N}")

# --- Hodge datum: rank of gadget span = 64 - dim annihilator ------------------
rows = []
for e in range(64):
    rr = 0
    for j, m in enumerate(masks):
        if (m >> e) & 1:
            rr |= 1 << j
    rows.append(rr)
r = 0
for c in range(N):
    p = next((i for i in range(r, 64) if (rows[i] >> c) & 1), None)
    if p is None:
        continue
    rows[r], rows[p] = rows[p], rows[r]
    for i in range(64):
        if i != r and (rows[i] >> c) & 1:
            rows[i] ^= rows[r]
    r += 1
print(f"rank span = {r} of 64  ->  annihilator (ker eps^*) has dim {64 - r}")
print(f"  => universe-sufficiency certificate: {'NONE NEEDED (harmonic part always 0)' if r == 64 else 'NONZERO'}")

# --- weight 2 -----------------------------------------------------------------
bymask = defaultdict(list)
for j, m in enumerate(masks):
    bymask[m].append(j)
w2 = [tuple(v) for v in bymask.values() if len(v) > 1]
print(f"\nweight-2 syzygies (mask collisions): {sum(len(v) for v in w2)} gadgets in "
      f"{len(w2)} collision classes")
for v in w2[:3]:
    print("   collision class:", [tuple(tuple(sorted(p)) for p in gadgets[j]) for j in v])

# --- weight 3 -----------------------------------------------------------------
single = {m: j for m, l in bymask.items() for j in [l[0]]}   # representative
triples = set()
for i in range(N):
    mi = masks[i]
    for j in range(i + 1, N):
        t = single.get(mi ^ masks[j])
        if t is not None and t > j:
            triples.add(tuple(sorted((i, j, t))))
print(f"weight-3 syzygies: {len(triples)}")
for t in list(triples)[:5]:
    print("   ", [tuple(tuple(sorted(p)) for p in gadgets[j]) for j in t])

# --- weight 4 (structured collisions only: universe is tiny vs 2^64) ----------
pairxor = {}
quad = set()
for i in range(N):
    mi = masks[i]
    for j in range(i + 1, N):
        x = mi ^ masks[j]
        if x in pairxor:
            for (a, b) in pairxor[x]:
                if len({i, j, a, b}) == 4:
                    quad.add(tuple(sorted((i, j, a, b))))
            if len(pairxor[x]) > 5000:      # degenerate class guard
                pass
        pairxor.setdefault(x, []).append((i, j))
print(f"weight-4 syzygies: {len(quad)}")

# --- where does the algorithm-changing syzygy live? ---------------------------
def name2key(keys):
    out = []
    for fa, fb, fc in keys:
        ka = frozenset((int(x[1]) - 1, int(x[2]) - 1) for x in fa)
        kb = frozenset((int(x[1]) - 1, (int(x[2])) - 1) for x in fb)
        kc = frozenset((int(x[1]) - 1, int(x[2]) - 1) for x in fc)
        out.append(gadgets.index((ka, kb, kc)))
    return out
d_star = set(name2key(strassen_keys())) | set(naive)
acc = 0
for g in d_star:
    acc ^= masks[g]
print(f"\nd* = Strassen XOR naive: weight {len(d_star)}, epsilon-check: {acc == 0}")
print(f"  => shortest stated skeleton (<=4) contains it: {len(d_star) <= 4}")
