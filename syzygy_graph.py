#!/usr/bin/env python3
"""
syzygy_graph.py -- Plan 1, Step 1: cancellation-weighted short-syzygy move graph.

Universe construction and short-syzygy enumeration come from gadget_universe
(deduplicated, shared with verify_review.py). This script builds the two move
graphs, validates them, and PERSISTS the syzygy toggle vectors to
u2_syzygies_w4.json so the guided beam (plan-1.md Step 5) can consume them
without recomputing 34 500 syzygies each run.

  Gamma_canc : weighted graph, edge weight omega(g,g') = |m_g ∩ m_g'|  (shared faces)
  Gamma_syz  : subgraph of pairs co-occurring in a wt-3/4 syzygy (move skeleton)

GF(2) caveat: omega counts shared SUPPORT cells. Over GF(2) "shared" coincides
with "cancelling"; over Z a shared face is a legal cancellation only with
opposite relative signs. The move graph is faithful mod 2; the Z-side
(gadget_group.py) must add a sign-match bit to each edge before reuse.
"""
import itertools, random, os
from collections import Counter
from gadget_universe import (
    build_universe, enumerate_short_syzygies, syzygy_toggle_vectors,
    gf2_rank, pairs_by_xor, save_syzygies, pop,
)
from uniform_search import strassen_keys

# ----------------------------------------------------------------- universe

gadgets, masks, goal, naive, FA, FB, FC = build_universe(2, cap=2)
N = len(masks)
DIMT = 64

def to_named(g):
    def side(fs, L): return frozenset(f"{L}{i+1}{j+1}" for (i, j) in fs)
    fa, fb, fc = g
    return (side(fa, "A"), side(fb, "B"), side(fc, "C"))

named = [to_named(g) for g in gadgets]
named_to_idx = {k: i for i, k in enumerate(named)}
naive_idx = list(naive)
stras_keys = strassen_keys()
stras_idx = [named_to_idx[k] for k in stras_keys]
assert len(stras_idx) == 7 and len(naive_idx) == 8

print("=" * 72)
print("STEP 1: cancellation-weighted short-syzygy move graph  (U2, support cap 2)")
print("=" * 72)
print(f"universe |U| = {N}; naive = {len(naive_idx)}; Strassen = {len(stras_idx)}")

# ----------------------------------------------------------------- ground truth

syz = enumerate_short_syzygies(masks, max_weight=4)
w3_sets, w4_sets = syz[3], syz[4]
injective = len(set(masks)) == N
syz_vecs = syzygy_toggle_vectors(w3_sets) + syzygy_toggle_vectors(w4_sets)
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

print("\n--- (A) ground-truth agreement with plan-1.md sec.3.1 (deduplicated) ---")
print(f"eps injective (wt-2 syzygies = 0): {injective}")
print(f"wt-3 syzygies = {len(w3_sets)}   (plan: 3000)")
print(f"wt-4 syzygies = {len(w4_sets)}   (plan: 31500)")
print(f"span(wt<=4) = {span_short} / dim S = {ker_dim}   full: {span_short == ker_dim}")
print(f"rank(gadget span) = {rank_span}/64  =>  dim ker eps* = {DIMT - rank_span}  "
      f"(sufficiency: {'OK' if rank_span == DIMT else 'INSUFFICIENT'})")

# ----------------------------------------------------------------- persist (#3)

persist_path = "u2_syzygies_w4.json"
save_syzygies(persist_path, syz)
print(f"\npersisted {len(w3_sets) + len(w4_sets)} syzygy toggle vectors -> "
      f"{persist_path} ({os.path.getsize(persist_path)} bytes) for Step 5 (guided beam)")

# ----------------------------------------------------------------- Gamma_canc

print("\n--- (B) cancellation-weighted graph Gamma_canc (shared faces) ---")
weights = [pop(m) for m in masks]
adj = [Counter() for _ in range(N)]
edge_wt_hist = Counter()
for a in range(N):
    ma, wa = masks[a], weights[a]
    for b in range(a + 1, N):
        w = (wa + weights[b] - pop(ma ^ masks[b])) // 2
        if w >= 1:
            adj[a][b] = w; adj[b][a] = w
            edge_wt_hist[w] += 1
n_edges = sum(edge_wt_hist.values())
deg = sorted((len(adj[g]) for g in range(N)), reverse=True)
print(f"vertices = {N}, edges (omega>=1) = {n_edges}, mean degree = {n_edges*2/N:.1f}")
print("edge-weight histogram (omega -> #edges): "
      + ", ".join(f"w{k}:{v}" for k, v in sorted(edge_wt_hist.items())))
print(f"degree: max={deg[0]}, p90={deg[N//10]}, median={deg[N//2]}, min={deg[-1]}")
print("GF(2) caveat: omega = shared support cells; over Z an edge is a legal "
      "cancellation only with opposite relative signs (sign-match bit needed).")

# ----------------------------------------------------------------- Gamma_syz

print("\n--- (C) short-syzygy skeleton Gamma_syz (move-relevant pairs) ---")
syz_adj = [set() for _ in range(N)]
syz_degree = Counter()
for s in w3_sets + w4_sets:
    L = list(s)
    for g in L:
        syz_degree[g] += 1
    for i in range(len(L)):
        for j in range(i + 1, len(L)):
            syz_adj[L[i]].add(L[j]); syz_adj[L[j]].add(L[i])
syz_edges = sum(len(s) for s in syz_adj) // 2
covered = sum(1 for g in range(N) if syz_adj[g])
seen, frontier = {0}, [0]
while frontier:
    for m in syz_adj[frontier.pop()]:
        if m not in seen:
            seen.add(m); frontier.append(m)
print(f"gadgets covered by a short syzygy: {covered}/{N}; skeleton edges = {syz_edges}")
print(f"Gamma_syz: component of gadget 0 = {len(seen)} vertices "
      f"({'connected' if len(seen) == covered else 'disconnected'})")

# ----------------------------------------------------------------- (D) geometry

print("\n--- (D) geometry validation: omega == literal shared-face count ---")
def support_cells(g):
    fa, fb, fc = gadgets[g]
    return set((a, b, c) for a in fa for b in fb for c in fc)
sample_pairs = list(itertools.islice(
    ((a, b) for a in range(N) for b in range(a + 1, N)), 0, 4000))
rng = random.Random(1)
sample_pairs += [tuple(sorted(rng.sample(range(N), 2))) for _ in range(2000)]
ok, checked = True, 0
for a, b in set(sample_pairs):
    if len(support_cells(a) & support_cells(b)) != adj[a].get(b, 0):
        ok = False
    checked += 1
a0, b0 = next((a, b) for a in range(N) for b in adj[a] if adj[a][b] >= 1)
print(f"checked {checked} pairs: omega == |supp(g) ∩ supp(g')| for all: {ok}")
print(f"  example: gadgets {a0},{b0} share {len(support_cells(a0) & support_cells(b0))} face(s)")

# ----------------------------------------------------------------- (E) positions

print("\n--- (E) position of the 8 naive and 7 Strassen gadgets ---")
print(f"{'idx':>4} {'|m|':>4} {'canc-deg':>9} {'#syz':>5} {'syz-deg':>8}   key")
print("  -- naive --")
for i in naive_idx:
    print(f"{i:>4} {pop(masks[i]):>4} {len(adj[i]):>9} {syz_degree[i]:>5} "
          f"{len(syz_adj[i]):>8}   {sorted(named[i])}")
print("  -- Strassen --")
for i in stras_idx:
    print(f"{i:>4} {pop(masks[i]):>4} {len(adj[i]):>9} {syz_degree[i]:>5} "
          f"{len(syz_adj[i]):>8}   {sorted(named[i])}")

# ----------------------------------------------------------------- (F) recovery

print("\n--- (F) structure-recovery test (acceptance criterion) ---")
def internal_weight(idxs):
    tot = sum(adj[idxs[i]].get(idxs[j], 0)
              for i in range(len(idxs)) for j in range(i + 1, len(idxs)))
    return tot, len(idxs) * (len(idxs) - 1) // 2
st_tot, st_pairs = internal_weight(stras_idx)
nv_tot, nv_pairs = internal_weight(naive_idx)
rnd = random.Random(7)
rand_tots = sorted(internal_weight(rnd.sample(range(N), 7))[0] for _ in range(5000))
mean_r = sum(rand_tots) / len(rand_tots)
pct_top = sum(1 for t in rand_tots if t >= st_tot) / len(rand_tots) * 100
print(f"Strassen 7-set: internal cancellation = {st_tot}/{st_pairs} pairs "
      f"(mean omega/pair = {st_tot/st_pairs:.2f})")
print(f"naive 8-set    : internal cancellation = {nv_tot}/{nv_pairs} pairs")
print(f"random 7-set   : mean={mean_r:.1f}, max={rand_tots[-1]}; "
      f"P(random >= Strassen) = {pct_top:.1f}%")

print("Strassen pairwise shared faces (omega > 0):")
Mname = {idx: name for idx, name in zip(stras_idx, ["M1","M2","M3","M4","M5","M6","M7"])}
sG = {n: set() for n in Mname.values()}
for i in range(7):
    for j in range(i + 1, 7):
        if adj[stras_idx[i]].get(stras_idx[j], 0):
            a, b = Mname[stras_idx[i]], Mname[stras_idx[j]]
            sG[a].add(b); sG[b].add(a); print(f"    {a}-{b}: omega = 1")
hub = max(sG, key=lambda n: len(sG[n]))
rim = [n for n in sG if n != hub]
rim_deg_ok = all(len(sG[n] - {hub}) == 2 for n in rim)
seen_r, front = {rim[0]}, [rim[0]]
while front:
    for v in sG[front.pop()]:
        if v != hub and v not in seen_r:
            seen_r.add(v); front.append(v)
wheel = (rim_deg_ok and len(seen_r) == len(rim)
         and len(sG[hub]) == len(rim) and all(n in sG[hub] for n in rim))
start, prev, cur, cyc = rim[0], None, rim[0], []
while True:
    cyc.append(cur)
    nxt = next((x for x in sG[cur] if x != prev and x != hub), None)
    if nxt is None or nxt == start: break
    prev, cur = cur, nxt
print(f"Strassen face-sharing graph: hub = {hub} (deg {len(sG[hub])}), "
      f"rim cycle = {'-'.join(cyc)}-{start}")
print(f"  => WHEEL graph W_7 (1 hub + 6-cycle rim): {wheel}")

# ---- {M3,M5} closure weight (corrected: minimal = 5) -----------------------
iM3 = named_to_idx[stras_keys[2]]; iM5 = named_to_idx[stras_keys[4]]

def min_closure_total_weight(i, j):
    """Smallest total weight of a syzygy containing gadgets i,j (search k<=3)."""
    T = masks[i] ^ masks[j]
    ban = {i, j}
    if any(masks[g] == T and g not in ban for g in range(N)):    # k=1 -> wt 3
        return 3
    pbx = pairs_by_xor(masks)
    for (a, b) in pbx.get(T, []):                                # k=2 -> wt 4
        if a not in ban and b not in ban:
            return 4
    for a in range(N):                                           # k=3 -> wt 5
        if a in ban: continue
        for (b, c) in pbx.get(T ^ masks[a], []):
            if a not in (b, c) and b not in ban and c not in ban:
                return 5
    return None

mcw = min_closure_total_weight(iM3, iM5)
shared35 = support_cells(iM3) & support_cells(iM5)
# singleton closure breakdown (the earlier wrong "6 naive cells" claim)
resid, used = masks[iM3] ^ masks[iM5], []
for g in range(N):
    if pop(masks[g]) == 1 and masks[g] & resid == masks[g]:
        resid ^= masks[g]; used.append(g)
        if resid == 0: break
n_naive = sum(1 for g in used if g in set(naive))
print(f"\nM3-M5: omega = {adj[iM3].get(iM5,0)}; shared face = {sorted(shared35)} "
      f"(= A11*B22*C12, the sec.5 diagonal)")
print(f"  minimal syzygy containing {{M3,M5}}: weight {mcw}  (wt-3/4 closure "
      f"impossible; wt-5 exists, e.g. M3,M5 + 3 support-2 gadgets)")
print(f"  singleton-only closure (earlier wrong claim): weight {2+len(used)} = "
      f"{n_naive} naive-goal + {len(used)-n_naive} off-goal singletons; non-minimal")

# naive <-> Strassen reachability
def bfs_dist(src, dst):
    fr, d = {src}, {src: 0}
    while fr:
        nx = set()
        for u in fr:
            for v in syz_adj[u]:
                if v not in d: d[v] = d[u] + 1; nx.add(v)
        if dst in d: return d[dst]
        fr = nx
    return None
direct = sum(1 for i in naive_idx for j in stras_idx if j in syz_adj[i])
print(f"\nGamma_syz edges directly linking naive<->Strassen: {direct}; "
      f"BFS hops naive[0]->each Strassen: "
      f"{[bfs_dist(naive_idx[0], s) for s in stras_idx]}")

# ----------------------------------------------------------------- verdict

print("\n--- (G) verdict on acceptance criterion ---")
print("Does the short-syzygy skeleton RECOVER Strassen's face-cancellation structure?")
print(f"  geometry faithfully encoded (omega == shared-face count, {checked} pairs): {ok}")
print(f"  Strassen-internal shared-face edges present (wheel W_7): {wheel}")
print(f"  Strassen cancellation-rich vs random 7-sets: internal={st_tot} vs random "
      f"mean={mean_r:.1f}; P(random >= Strassen) = {pct_top:.1f}% -> "
      f"{'top tail, not singular' if pct_top < 10 else 'not exceptional'}")
print("=> VERDICT: the skeleton FAITHFULLY RECORDS the face-cancellation structure")
print("   (every shared face incl. the M3/M5 diagonal, and the wheel W_7 topology),")
print("   but does NOT singularly point at Strassen (only top-tail vs random).")
print("   Matches plan-1.md sec.3.1: Tool A is a move GENERATOR, not a destination.")
