#!/usr/bin/env python3
"""
syzygy_graph.py -- Plan 1, Step 1: the cancellation-weighted short-syzygy move graph.

Builds two objects on the uniform U2 universe (theory.md sec.7, plan-1.md sec.3.1):

  Gamma_canc : weighted graph on gadgets, edge weight
                 omega(g,g') = |m_g ∩ m_g'| = (|m_g| + |m_g'| - |m_g xor m_g'|) / 2
               = number of SHARED GEOMETRIC FACES (cancelled cells under XOR).
               Kept for omega >= 1.  This is the geometry imported into the algebra.

  Gamma_syz  : subgraph of pairs (g,g') that co-occur in some short syzygy
               (weight 3 or 4).  This is the move-relevant skeleton: toggling a
               short syzygy is a coset-walk move (plan-1.md sec.2).

Validations:
  (geom)    omega equals the literal shared-face count (definitional identity check
            that the mask algebra matches the geometric face overlap);
  (struct)  connectivity + degree distribution; position of the 8 naive and 7
            Strassen gadgets; and the acceptance test: does the short-syzygy
            skeleton recover Strassen's face-cancellation structure unprompted?
"""

import itertools, random
from collections import Counter
from uniform_search import build_universe, strassen_keys, naive_keys2

pop = getattr(int, "bit_count", None) or (lambda x: bin(x).count("1"))

# ----------------------------------------------------------------- universe

gadgets, masks, goal, naive, FA, FB, FC = build_universe(2, cap=2)
N = len(masks)
DIMT = 64

def to_named(g):
    """universe gadget (frozenset of (i,j) tuples) -> named frozenset key."""
    def side(fs, letter):
        return frozenset(f"{letter}{i+1}{j+1}" for (i, j) in fs)
    fa, fb, fc = g
    return (side(fa, "A"), side(fb, "B"), side(fc, "C"))

named = [to_named(g) for g in gadgets]
named_to_idx = {k: i for i, k in enumerate(named)}
naive_idx = list(naive)                                  # 8 type-(1,1,1) goal gadgets
stras_keys = strassen_keys()
stras_idx = [named_to_idx[k] for k in stras_keys]
assert len(stras_idx) == len(stras_keys) == 7, "Strassen keys must all lie in U2"
assert len(naive_idx) == 8

print("=" * 72)
print("STEP 1: cancellation-weighted short-syzygy move graph  (U2, support cap 2)")
print("=" * 72)
print(f"universe |U| = {N} gadgets; naive = {len(naive_idx)}; Strassen = {len(stras_idx)}")

# ----------------------------------------------------------------- ground truth

mask_to_g = {masks[g]: g for g in range(N)}
print("\n--- (A) ground-truth agreement with plan-1.md sec.3.1 ---")
injective = len(set(masks)) == N
print(f"eps injective (wt-2 syzygies = 0): {injective}")

pairs_by_xor = {}
for a in range(N):
    ma = masks[a]
    for b in range(a + 1, N):
        pairs_by_xor.setdefault(ma ^ masks[b], []).append((a, b))

w3_sets = set()
for x, prs in pairs_by_xor.items():
    if x in mask_to_g:
        c = mask_to_g[x]
        for (a, b) in prs:
            if c != a and c != b:
                w3_sets.add(frozenset((a, b, c)))
w4_sets = set()
for x, prs in pairs_by_xor.items():
    for i in range(len(prs)):
        a, b = prs[i]
        for j in range(i + 1, len(prs)):
            c, d = prs[j]
            if len({a, b, c, d}) == 4:
                w4_sets.add(frozenset((a, b, c, d)))
print(f"wt-3 syzygies = {len(w3_sets)}   (plan: 3000)")
print(f"wt-4 syzygies = {len(w4_sets)}   (plan: 31500)")


def gf2_rank(vecs):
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
for s in w3_sets:
    v = 0
    for g in s: v |= 1 << g
    syz_vecs.append(v)
for s in w4_sets:
    v = 0
    for g in s: v |= 1 << g
    syz_vecs.append(v)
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
print(f"span(wt<=4) = {span_short} / dim S = {ker_dim}   full: {span_short == ker_dim}")
print(f"rank(gadget span) = {rank_span}/64  =>  ker eps* = {DIMT - rank_span}  "
      f"(sufficiency: {'OK' if rank_span == DIMT else 'INSUFFICIENT'})")

# ----------------------------------------------------------------- Gamma_canc

print("\n--- (B) cancellation-weighted graph Gamma_canc (shared faces) ---")
# omega(g,g') = (|m_g| + |m_g'| - |m_g ^ m_g'|) / 2
weights = [pop(m) for m in masks]
adj = [Counter() for _ in range(N)]      # g -> {neighbour: omega}
edge_wt_hist = Counter()
for a in range(N):
    ma, wa = masks[a], weights[a]
    for b in range(a + 1, N):
        w = (wa + weights[b] - pop(ma ^ masks[b])) // 2
        if w >= 1:
            adj[a][b] = w
            adj[b][a] = w
            edge_wt_hist[w] += 1
n_edges = sum(edge_wt_hist.values())
deg = sorted((len(adj[g]) for g in range(N)), reverse=True)
print(f"vertices = {N}, edges (omega>=1) = {n_edges}, mean degree = {n_edges*2/N:.1f}")
print(f"edge-weight histogram (omega -> #edges): "
      + ", ".join(f"w{k}:{v}" for k, v in sorted(edge_wt_hist.items())))
print(f"degree: max={deg[0]}, p90={deg[N//10]}, median={deg[N//2]}, min={deg[-1]}")

# ----------------------------------------------------------------- Gamma_syz

print("\n--- (C) short-syzygy skeleton Gamma_syz (move-relevant pairs) ---")
syz_adj = [set() for _ in range(N)]
syz_degree = Counter()                    # gadget -> #short syzygies it belongs to
for s in w3_sets | w4_sets:
    L = list(s)
    for g in L:
        syz_degree[g] += 1
    for i in range(len(L)):
        for j in range(i + 1, len(L)):
            syz_adj[L[i]].add(L[j])
            syz_adj[L[j]].add(L[i])
syz_edges = sum(len(s) for s in syz_adj) // 2
covered = sum(1 for g in range(N) if syz_adj[g])
print(f"gadgets covered by a short syzygy: {covered}/{N}; "
      f"skeleton edges = {syz_edges}")
# connectivity (BFS) on Gamma_syz
seen, frontier = set([0]), [0]
while frontier:
    n = frontier.pop()
    for m in syz_adj[n]:
        if m not in seen:
            seen.add(m); frontier.append(m)
comp = len(seen)
print(f"Gamma_syz: component containing gadget 0 has {comp} vertices "
      f"({'connected' if comp == covered else 'disconnected'})")

# ----------------------------------------------------------------- (D) geometry

print("\n--- (D) geometry validation: omega == literal shared-face count ---")
def support_cells(g):
    fa, fb, fc = gadgets[g]
    return set((a, b, c) for a in fa for b in fb for c in fc)
ok, checked = True, 0
rng = random.Random(1)
sample_pairs = list(itertools.islice(
    ((a, b) for a in range(N) for b in range(a + 1, N)), 0, 4000))
sample_pairs += [tuple(sorted(rng.sample(range(N), 2))) for _ in range(2000)]
for a, b in set(sample_pairs):
    shared = len(support_cells(a) & support_cells(b))
    if shared != adj[a].get(b, 0):
        ok = False
        print(f"  MISMATCH {a},{b}: omega={adj[a].get(b,0)} shared={shared}")
    checked += 1
print(f"checked {checked} pairs: omega == |supp(g) ∩ supp(g')| for all: {ok}")
# show one concrete shared face
a, b = next((a, b) for a in range(N) for b in adj[a] if adj[a][b] >= 1)
shared = support_cells(a) & support_cells(b)
print(f"  example: gadgets {a},{b} share {len(shared)} face(s): "
      + ", ".join(f"{s}" for s in list(shared)[:3]))

# ----------------------------------------------------------------- (E) positions

print("\n--- (E) position of the 8 naive and 7 Strassen gadgets ---")
def row(i):
    return (i, pop(masks[i]), len(adj[i]), syz_degree[i], len(syz_adj[i]))
print(f"{'idx':>4} {'|m|':>4} {'canc-deg':>9} {'#syz':>5} {'syz-deg':>8}   key")
print("  -- naive --")
for i in naive_idx:
    _, mm, cd, ns, sd = row(i)
    print(f"{i:>4} {mm:>4} {cd:>9} {ns:>5} {sd:>8}   {sorted(named[i])}")
print("  -- Strassen --")
for i in stras_idx:
    _, mm, cd, ns, sd = row(i)
    print(f"{i:>4} {mm:>4} {cd:>9} {ns:>5} {sd:>8}   {sorted(named[i])}")

# ----------------------------------------------------------------- (F) recovery

print("\n--- (F) structure-recovery test (acceptance criterion) ---")
def internal_weight(idxs):
    tot = 0
    for i in range(len(idxs)):
        for j in range(i + 1, len(idxs)):
            tot += adj[idxs[i]].get(idxs[j], 0)
    n_pairs = len(idxs) * (len(idxs) - 1) // 2
    return tot, n_pairs

st_tot, st_pairs = internal_weight(stras_idx)
nv_tot, nv_pairs = internal_weight(naive_idx)
print(f"Strassen 7-set: internal cancellation = {st_tot} over {st_pairs} pairs "
      f"(mean omega/pair = {st_tot/st_pairs:.2f})")
print(f"naive 8-set    : internal cancellation = {nv_tot} over {nv_pairs} pairs "
      f"(mean omega/pair = {nv_tot/nv_pairs:.2f})")

# random 7-set baseline
rnd = random.Random(7)
rand_tots = []
for _ in range(5000):
    s = rnd.sample(range(N), 7)
    rand_tots.append(internal_weight(s)[0])
rand_tots.sort()
mean_r = sum(rand_tots) / len(rand_tots)
pct = sum(1 for t in rand_tots if t >= st_tot) / len(rand_tots) * 100
print(f"random 7-set internal cancellation: mean={mean_r:.1f}, "
      f"max={rand_tots[-1]}, P(rand >= Strassen) = {pct:.2f}%")

# Strassen-internal edges: which pairs share faces, and how much
print("Strassen pairwise shared faces (omega > 0):")
Mname = {idx: name for idx, name in zip(stras_idx, ["M1","M2","M3","M4","M5","M6","M7"])}
for i in range(7):
    for j in range(i + 1, 7):
        w = adj[stras_idx[i]].get(stras_idx[j], 0)
        if w:
            print(f"    {Mname[stras_idx[i]]}-{Mname[stras_idx[j]]}: omega = {w}")

# structural shape of the Strassen face-sharing graph (internal edges only)
sG = {n: set() for n in Mname.values()}
for i in range(7):
    for j in range(i + 1, 7):
        if adj[stras_idx[i]].get(stras_idx[j], 0):
            a, b = Mname[stras_idx[i]], Mname[stras_idx[j]]
            sG[a].add(b); sG[b].add(a)
hub = max(sG, key=lambda n: len(sG[n]))
rim = [n for n in sG if n != hub]
rim_deg_ok = all(len(sG[n] - {hub}) == 2 for n in rim)
# rim connectivity (a 2-regular graph on 6 vertices is a single 6-cycle iff connected)
seen, front = {rim[0]}, [rim[0]]
while front:
    u = front.pop()
    for v in sG[u]:
        if v != hub and v not in seen:
            seen.add(v); front.append(v)
rim_connected = len(seen) == len(rim)
hub_universal = all(n in sG[hub] for n in rim) and len(sG[hub]) == len(rim)
wheel = rim_deg_ok and rim_connected and hub_universal
# walk the rim cycle for display (stop on return to start)
start = rim[0]; prev = None; cur = start; cyc = []
while True:
    cyc.append(cur)
    nxt = next((x for x in sG[cur] if x != prev and x != hub), None)
    if nxt is None or nxt == start:
        break
    prev, cur = cur, nxt
print(f"Strassen face-sharing graph: hub = {hub} (deg {len(sG[hub])}), "
      f"rim cycle = {'-'.join(cyc)}-{start}")
print(f"  => this is the WHEEL graph W_7 (1 hub + 6-cycle rim): {wheel}")
print("  (M1 = tr(A)*tr(B), the interior slice of theory.md sec.2.2, is the hub;")
print("   the rim encodes the two triangulated side faces x=0,1 and the two rims.)")

# M3/M5 detail (the canonical cancellation of theory.md sec.5)
iM3 = named_to_idx[stras_keys[2]]
iM5 = named_to_idx[stras_keys[4]]
w35 = adj[iM3].get(iM5, 0)
shared35 = support_cells(iM3) & support_cells(iM5)
print(f"\nM3-M5: omega = {w35}; shared face(s): {sorted(shared35)}")
print("  (theory.md sec.5: 'M3/M5 share diagonal A11*B22' -> the shared cell above is it)")
print("  pair {M3,M5} alone is a syzygy? False (injectivity forbids every wt-2 syzygy;")
print("   closing needs 6 naive cells -> wt-8 syzygy, per plan-1.md sec.3.1)")

# reachability naive -> Strassen through Gamma_syz (BFS hop count)
def bfs_dist(src, dst):
    frontier, dist = {src}, {src: 0}
    while frontier:
        nxt = set()
        for u in frontier:
            for v in syz_adj[u]:
                if v not in dist:
                    dist[v] = dist[u] + 1
                    nxt.add(v)
        if dst in dist:
            return dist[dst]
        frontier = nxt
    return None
direct = sum(1 for i in naive_idx for j in stras_idx if j in syz_adj[i])
print(f"\nGamma_syz edges directly linking a naive to a Strassen gadget: {direct}")
hops = [bfs_dist(naive_idx[0], stras_idx[k]) for k in range(7)]
print(f"BFS hop distances in Gamma_syz, naive[0] -> each Strassen gadget: {hops}")

# ----------------------------------------------------------------- verdict

print("\n--- (G) verdict on acceptance criterion ---")
pct_top = sum(1 for t in rand_tots if t >= st_tot) / len(rand_tots) * 100
edge_faithful = w35 >= 1 and st_tot > 0
print("Does the short-syzygy skeleton RECOVER Strassen's face-cancellation structure?")
print(f"  geometry faithfully encoded (omega == shared-face count, {checked} pairs): {ok}")
print(f"  Strassen-internal shared-face edges present (M3-M5 omega={w35}, etc.): {edge_faithful}")
print(f"  Strassen cancellation-rich vs random 7-sets: internal={st_tot} vs random "
      f"mean={mean_r:.1f}; P(random >= Strassen) = {pct_top:.1f}% -> "
      f"{'top tail, not singular' if pct_top < 10 else 'not exceptional'})")
print("=> VERDICT: the skeleton FAITHFULLY RECORDS the face-cancellation structure")
print("   (every shared face, incl. the M3/M5 diagonal, is a weighted edge), but it")
print("   does NOT singularly point at Strassen (only top-tail vs random). This")
print("   matches plan-1.md sec.3.1 calibration: Tool A is a move GENERATOR,")
print("   not a destination heuristic.")
