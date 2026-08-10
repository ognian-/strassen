"""Scratch verification for theory-3 claims: sign system, budget, co-slices,
seed census, atom-shift feasibility census.  Deterministic; prints only."""
import time, itertools
from collections import Counter, defaultdict
from gadget_universe import build_universe, enumerate_short_syzygies
from gadget_isotropy import get_u2_isotropy
from theory2_exact import _strassen_key_rows, _gadget_keys

t0 = time.time()
gadgets, masks, goal_mask, naive_idx, *_ = build_universe(2, cap=2)
keys = _gadget_keys(gadgets, 2)
key_to_index = {k: i for i, k in enumerate(keys)}
base_leader = tuple(sorted(key_to_index[r] for r in _strassen_key_rows()))
g16 = get_u2_isotropy().gadget_permutations
leaders = tuple(sorted({tuple(sorted(p[i] for i in base_leader)) for p in g16}))
assert len(leaders) == 4

def cells_of(g):  # set of bit positions
    m = masks[g]; out = set()
    while m:
        b = m & -m; out.add(b.bit_length() - 1); m ^= b
    return out

GOAL_CELLS = set()
mm = goal_mask
while mm:
    b = mm & -mm; GOAL_CELLS.add(b.bit_length() - 1); mm ^= b
N2 = 4
def cell_to_abc(p):
    ic = p % N2; ib = (p // N2) % N2; ia = p // (N2 * N2)
    return ((ia // 2, ia % 2), (ib // 2, ib % 2), (ic // 2, ic % 2))

# ---------------------------------------------------------------- GF(2) util
def gf2_solve(rows, rhs, nv):
    """rows: list of int bitmasks. -> (ok, rank, kernel_dim, particular, free_cols, pivots)"""
    rows = rows[:]; rhs = rhs[:]
    pivots = {}; r = 0
    for c in range(nv):
        k = next((k for k in range(r, len(rows)) if (rows[k] >> c) & 1), None)
        if k is None: continue
        rows[r], rows[k] = rows[k], rows[r]; rhs[r], rhs[k] = rhs[k], rhs[r]
        for k2 in range(len(rows)):
            if k2 != r and (rows[k2] >> c) & 1:
                rows[k2] ^= rows[r]; rhs[k2] ^= rhs[r]
        pivots[c] = r; r += 1
    for k in range(r, len(rows)):
        if rhs[k] & 1: return (False, r, None, None, None, None)
    part = 0
    for c, rr in pivots.items():
        if rhs[rr] & 1: part |= (1 << c)
    free = [c for c in range(nv) if c not in pivots]
    ker = []
    for f in free:
        v = 1 << f
        for c, rr in pivots.items():
            if (rows[rr] >> f) & 1: v |= (1 << c)
        ker.append(v)
    return (True, r, len(free), part, ker, pivots)

def sign_system(word):
    """word: iterable of gadget indices. Returns (ok, data)."""
    word = tuple(sorted(word))
    cov = defaultdict(list)
    for g in word:
        for p in cells_of(g): cov[p].append(g)
    # classify
    cov_hist = Counter(len(v) for v in cov.values())
    if any((p in GOAL_CELLS and len(v) != 1) or (p not in GOAL_CELLS and len(v) != 2)
           for p, v in cov.items()):
        return (False, {"reason": "not-clean", "cov_hist": dict(cov_hist)})
    vid = {}; rows = []; rhs = []
    for p, v in cov.items():
        a, b, c = cell_to_abc(p)
        bits = 0
        for g in v:
            fa, fb, fc = gadgets[g]
            for leg, e in ((0, a), (1, b), (2, c)):
                key = (g, leg, e)
                if key not in vid: vid[key] = len(vid)
                bits |= 1 << vid[key]
        rows.append(bits); rhs.append(0 if p in GOAL_CELLS else 1)
    ok, rank, kdim, part, ker, piv = gf2_solve(rows, rhs, len(vid))
    return (True, {"nv": len(vid), "rank": rank, "kdim": kdim,
                   "part": part, "ker": ker, "cov_hist": dict(cov_hist),
                   "vid": dict(vid)})

# ---------------------------------------------------------------- Part A
print("=" * 66); print("PART A: leader sign system (all four leaders)")
for li, leader in enumerate(leaders):
    s = sign_system(leader)[1]
    # cell multiplicities
    ch = Counter()
    for p in range(64):
        c = sum(1 for g in leader if (masks[g] >> p) & 1)
        if c: ch[("G" if p in GOAL_CELLS else "J", c)] += 1
    print(f" leader {li}: cells={dict(ch)}  nv={s['nv']} rank={s['rank']} kdim={s['kdim']}")
assert all(sign_system(L)[1]["kdim"] == 17 for L in leaders)

# full coset census on all leaders (identical enumerator expected)
hists = []
for L in leaders:
    sd = sign_system(L)[1]
    part, ker = sd["part"], sd["ker"]
    h = Counter()
    for bits in range(1 << len(ker)):
        w = part; bk = bits
        while bk:
            b = (bk & -bk).bit_length() - 1; w ^= ker[b]; bk &= bk - 1
        h[bin(w).count("1")] += 1
    hists.append(h)
print(" all four enumerators identical:", len({tuple(sorted(h.items())) for h in hists}) == 1)
s = sign_system(leaders[0])[1]
part, ker = s["part"], s["ker"]
hist = Counter(); minimizers = []
for bits in range(1 << len(ker)):
    w = part
    bk = bits
    while bk:
        b = (bk & -bk).bit_length() - 1; w ^= ker[b]; bk &= bk - 1
    pc = bin(w).count("1")
    hist[pc] += 1
lw = min(hist)
for bits in range(1 << len(ker)):
    w = part
    bk = bits
    while bk:
        b = (bk & -bk).bit_length() - 1; w ^= ker[b]; bk &= bk - 1
    if bin(w).count("1") == lw:
        minimizers.append((bits, w))
print(f" coset weight enumerator (low end): "
      f"{dict(sorted((k, v) for k, v in hist.items() if v and k <= 12))}")
print(f" budget (min weight) = {lw}; #minimizers = {len(minimizers)}")
m0, m1 = minimizers[0][1], minimizers[1][1]
diff = m0 ^ m1
# decode minimizer 0 per gadget
vid = s["vid"]
inv = {i: k for k, i in vid.items()}
for tag, w in (("m0", m0), ("m1", m1)):
    per_gadget = Counter()
    for bit in range(36):
        if (w >> bit) & 1:
            per_gadget[inv[bit][0]] += 1
    negs = defaultdict(list)
    for bit in range(36):
        if (w >> bit) & 1:
            g, leg, e = inv[bit]
            negs[g].append("ABC"[leg] + f"{e[0]}{e[1]}")
    print(f" {tag} negatives per gadget: {dict(per_gadget)}")
    print("   entries:", {g: sorted(v) for g, v in negs.items()})
print(" seed (incidence-2 gadget) in leader0:",
      [g for g in leaders[0] if bin(masks[g] & goal_mask).count('1') == 2])
diffsupp = [inv[b] for b in range(36) if (diff >> b) & 1]
print(f" weight of minimizer XOR = {bin(diff).count('1')}; support size {len(diffsupp)}")
print(" XOR support (gadget,leg,entry):", diffsupp)

# co-slice & pin data per gadget of leader 0
print("\n Per-gadget star data (leader 0):")
for g in leaders[0]:
    junk = sorted(cells_of(g) - GOAL_CELLS)
    goals = sorted(cells_of(g) & GOAL_CELLS)
    for leg in range(3):
        pass
    rows_ = []
    for leg in range(3):
        d = defaultdict(lambda: [0, 0])
        for p in cells_of(g):
            e = cell_to_abc(p)[leg]
            d[e][p in GOAL_CELLS] += 1
        rows_.append("; ".join(f"{i[0]}{i[1]}:{v[0]}j+{v[1]}g" for i, v in sorted(d.items())))
    print(f"  g{g} prof={''.join(str(len(legs)) for legs in gadgets[g])}: "
          + " | ".join("ABC"[leg] + "-> " + rows_[leg] for leg in range(3)))

# ---------------------------------------------------------------- Part B
print("\n" + "=" * 66); print("PART B: 64-seed co-slice/star census (per G16-orbit)")
incidence = [bin(m & goal_mask).count("1") for m in masks]
seeds = [i for i, v in enumerate(incidence) if v == 2]
seedset = set(seeds)
seen = set(); orbits = []
for p in g16:
    pass
for s0 in seeds:
    if s0 in seen: continue
    orb = sorted({p[s0] for p in g16})
    seen.update(orb); orbits.append(orb)
completing = sorted({next(g for g in L if incidence[g] == 2) for L in leaders})
print(" completing seeds:", completing)
def star_data(g):
    junk = sorted(cells_of(g) - GOAL_CELLS)
    prof = "".join(str(len(x)) for x in gadgets[g])
    res = []
    for leg in range(3):
        dj = defaultdict(int); dg = defaultdict(int)
        for p in junk: dj[cell_to_abc(p)[leg]] += 1
        for p in cells_of(g) & GOAL_CELLS: dg[cell_to_abc(p)[leg]] += 1
        blocked = sum(1 for e in dj if dg.get(e))            # junk-slices that also hold a goal
        res.append((len(dj), blocked))
    covnum = min(r[0] for r in res)                          # min #slices to cover junk star
    pinfree_legs = [leg for leg in range(3) if res[leg][1] == 0 and res[leg][0] <= 2]
    unblocked_single_flip = any(res[leg][1] < res[leg][0] for leg in range(3))
    # exists a slice with junk AND no goal -> gadget can pay with one flip w/o violating pins
    pure_junk_slice = any(res[leg][1] == 0 for leg in range(3))  # some leg has no goal-junk mixing
    return prof, len(junk), res, covnum, unblocked_single_flip
for orb in sorted(orbits, key=lambda o: (len(o), o[0])):
    prof, nj, res, covnum, ubs = star_data(orb[0])
    mark = "COMPLETING" if orb[0] in completing else ""
    print(f"  orbit size {len(orb)} prof {prof} junk {nj} "
          f"slices(distJ,blocked) A{res[0]} B{res[1]} C{res[2]} cov# {covnum} "
          f"unblocked-flip-exists {ubs}  {mark}")

# ---------------------------------------------------------------- Part C
print("\n" + "=" * 66); print("PART C: leader+atom shifts (L0-valid non-leader words)")
print(" generating weight-3 atoms ...")
t1 = time.time()
syz = enumerate_short_syzygies(masks, 3)[3]
print(f" {len(syz)} weight-3 atoms in {time.time()-t1:.1f}s")
stats = Counter(); clean_infeasible = []; clean_budget = Counter()
words_seen = set()
for L in leaders:
    for atom in syz:
        w = sorted(set(L) ^ set(atom))
        key = tuple(w)
        if key in words_seen: continue
        words_seen.add(key)
        ok, data = sign_system(w)
        if not ok:
            stats["dirty"] += 1
            continue
        if data["kdim"] is None:
            stats["clean_infeasible"] += 1
            if len(clean_infeasible) < 4: clean_infeasible.append(w)
            continue
        stats["clean_feasible"] += 1
        if 0 < data["kdim"] <= 20:                              # affordable min-weight
            part, ker = data["part"], data["ker"]
            w2 = part; best = bin(w2).count("1"); prev = 0
            for step in range(1, 1 << len(ker)):                # Gray-code walk
                b = step ^ (step >> 1); db = b ^ prev; prev = b
                fb = (db & -db).bit_length() - 1; w2 ^= ker[fb]
                pc = bin(w2).count("1")
                if pc < best: best = pc
            clean_budget[best] += 1
print(f" distinct shifted words: {len(words_seen)}")
print(" stats:", dict(stats))
print(" budget distribution on kdim<=20 clean feasible words:", dict(sorted(clean_budget.items())))
print(" example clean-but-infeasible words:", clean_infeasible[:2])

# deeper hunt: shifted by PAIRS of weight-3 atoms (deterministic subsample)
print("\n double-atom shift hunt (20000 sampled pairs x 4 leaders) ...")
import random
rng = random.Random(0)
trip = [tuple(sorted(a)) for a in syz]
stats2 = Counter(); bad2 = []
words2 = set()
pairs = [tuple(sorted(rng.sample(range(len(trip)), 2))) for _ in range(20000)]
for L in leaders:
    for i, j in pairs:
        w = tuple(sorted(set(L) ^ set(trip[i]) ^ set(trip[j])))
        if w in words2: continue
        words2.add(w)
        ok, data = sign_system(w)
        if not ok: stats2["dirty"] += 1; continue
        if data["kdim"] is None:
            stats2["clean_infeasible"] += 1
            if len(bad2) < 3: bad2.append(w)
        else: stats2["clean_feasible"] += 1
print(" distinct double-shift words:", len(words2), " stats:", dict(stats2))
print(" infeasible samples:", [list(w) for w in bad2[:1]])

# wide hunt: leader0 + k random atoms, k in 2..5 (weights wander further out)
print("\n wide hunt: leader0 + k in {2..5} random weight-3 atoms, 40000 samples ...")
stats3 = Counter(); cleanw = Counter(); bad3 = 0; seen3 = set()
L0 = leaders[0]
for trial in range(40000):
    k = rng.randint(2, 5)
    picks = [trip[rng.randrange(len(trip))] for _ in range(k)]
    w = set(L0)
    for a in picks: w ^= set(a)
    w = tuple(sorted(w))
    if w in seen3: continue
    seen3.add(w)
    ok, data = sign_system(w)
    if not ok:
        stats3["dirty"] += 1; continue
    stats3["clean_total"] += 1
    cleanw[len(w)] += 1
    if data["kdim"] is None: bad3 += 1
print(" distinct:", len(seen3), " stats:", dict(stats3),
      " clean-by-weight:", dict(sorted(cleanw.items())), " infeasible:", bad3)
print(f"\n total time {time.time()-t0:.1f}s")
