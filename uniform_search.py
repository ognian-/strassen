#!/usr/bin/env python3
"""
uniform_search.py -- guided gadget search in the uniform 3-cell model (theory.md, sec.7).

Part I (n=2): universe = all gadgets with form supports <= 2 over GF(2)
   (10 forms per side -> 1000 multiplicative gadgets; naive 8 included).
   - full coset is intractable here (kernel dim ~ 9xx): this is exactly why
     guidance is needed;
   - residual pursuit: start from the naive configuration, toggle gadgets
     adjacent to the residual (Mayer-Vietoris locality), allow expansion kicks,
     keep a beam of best (residual weight, size) states;
   - success criterion: reach a solution of size <= 7 WITHOUT being shown
     Strassen; then check whether what was found lies in the cube orbit.

Part II (n=3): same pipeline for <3,3,3>: goal in 729-dim tensor space,
   45 forms per side -> 91125 gadgets, naive = 27 type-(1,1,1) gadgets.
   Context: 19 <= R(<3,3,3>) <= 23 over Q (Bläser / Laderman).
"""

import itertools, random, sys, time

pop = getattr(int, "bit_count", None) or (lambda x: bin(x).count("1"))


# ---------------------------------------------------------------- universes

def forms(entries, cap=2):
    out = []
    for s in range(1, cap + 1):
        out.extend(itertools.combinations(entries, s))
    return [frozenset(f) for f in out]


def build_universe(n, cap=2):
    EA = [(i, j) for i in range(n) for j in range(n)]
    EB = [(j, k) for j in range(n) for k in range(n)]
    EC = [(i, k) for i in range(n) for k in range(n)]
    FA, FB, FC = forms(EA, cap), forms(EB, cap), forms(EC, cap)
    naive, gadgets = [], []
    for fa in FA:
        for fb in FB:
            for fc in FC:
                gadgets.append((fa, fb, fc))
                if len(fa) == len(fb) == len(fc) == 1:
                    (i, j), (jj, k), (ii, kk) = next(iter(fa)), next(iter(fb)), next(iter(fc))
                    if j == jj and i == ii and k == kk:
                        naive.append(len(gadgets) - 1)
    N2 = n * n
    def pos(a, b, c):
        ia, ib, ic = a[0] * n + a[1], b[0] * n + b[1], c[0] * n + c[1]
        return ia * N2 * N2 + ib * N2 + ic
    masks = []
    for fa, fb, fc in gadgets:
        m = 0
        for a in fa:
            for b in fb:
                for c in fc:
                    m ^= 1 << pos(a, b, c)
        masks.append(m)
    goal = 0
    for g in naive:
        goal ^= masks[g]
    assert len(naive) == n ** 3, (len(naive), n ** 3)
    return gadgets, masks, goal, naive, FA, FB, FC


def bit_lists(masks, dim):
    bl = [[] for _ in range(dim)]
    for gi, m in enumerate(masks):
        w = m
        while w:
            lsb = w & -w
            bl[lsb.bit_length() - 1].append(gi)
            w ^= lsb
    return bl


# ---------------------------------------------------------------- n=2 orbit

def strassen_keys():
    return [
        (frozenset({"A11","A22"}), frozenset({"B11","B22"}), frozenset({"C11","C22"})),
        (frozenset({"A21","A22"}), frozenset({"B11"}),        frozenset({"C21","C22"})),
        (frozenset({"A11"}),       frozenset({"B12","B22"}), frozenset({"C12","C22"})),
        (frozenset({"A22"}),       frozenset({"B11","B21"}), frozenset({"C11","C21"})),
        (frozenset({"A11","A12"}), frozenset({"B22"}),       frozenset({"C11","C12"})),
        (frozenset({"A11","A21"}), frozenset({"B11","B12"}), frozenset({"C22"})),
        (frozenset({"A12","A22"}), frozenset({"B21","B22"}), frozenset({"C11"})),
    ]

def naive_keys2():
    out = []
    for i in (1, 2):
        for j in (1, 2):
            for k in (1, 2):
                out.append((frozenset({f"A{i}{j}"}), frozenset({f"B{j}{k}"}),
                            frozenset({f"C{i}{k}"})))
    return out

def orbit_n2():
    V = {"A11": (0,0,1), "B11": (1,0,1), "A21": (1,1,1), "B12": (0,1,1),
         "A12": (0,0,0), "B21": (1,0,0), "A22": (1,1,0), "B22": (0,1,0)}
    name_of = {p: n for n, p in V.items()}
    typeA = frozenset(n for n in V if n[0] == "A")
    def idx(n): return int(n[1]), int(n[2])
    def c_of(a, b):
        a, b = sorted((a, b), key=lambda n: n[0])
        (i, j), (l, k) = idx(a), idx(b)
        return f"C{i}{k}"
    naam = naive_keys2()
    legal = []
    for pm in itertools.permutations(range(3)):
        for fl in itertools.product((0, 1), repeat=3):
            pi = {n: name_of[tuple(p[pm[t]] ^ fl[t] for t in range(3))]
                  for n, p in V.items()}
            imgA = frozenset(pi[n] for n in typeA)
            if imgA not in (typeA, frozenset(V) - typeA):
                continue
            swap = imgA != typeA
            cmap = {}
            ok = True
            for fa, fb, fc in naam:
                a, b, c = next(iter(fa)), next(iter(fb)), next(iter(fc))
                c2 = c_of(pi[b], pi[a]) if swap else c_of(pi[a], pi[b])
                if cmap.setdefault(c, c2) != c2:
                    ok = False
                    break
            if not ok:
                continue
            def tr(g, pi=pi, swap=swap, cmap=cmap):
                fa, fb, fc = g
                na, nb = (fb, fa) if swap else (fa, fb)
                return (frozenset(pi[x] for x in na),
                        frozenset(pi[x] for x in nb),
                        frozenset(cmap[x] for x in fc))
            if {tr(g) for g in naam} == set(naam):
                legal.append(tr)
    orbit = {frozenset(strassen_keys())}
    frontier = list(orbit)
    while frontier:
        s = frontier.pop()
        for tr in legal:
            s2 = frozenset(tr(g) for g in s)
            if s2 not in orbit:
                orbit.add(s2)
                frontier.append(s2)
    return orbit


# ---------------------------------------------------------------- the search

def beam_search(masks, goal, init_sel, bl, *, budget, W, D, rng,
                cap_per_bit=120, kick_sample=256, goalcover=None, log_prefix=""):
    """Residual pursuit: expand via multi-kicks from goal-covering gadgets,
    cancel via residual-adjacent gadgets; beam on (residual weight, size)."""
    t0 = time.monotonic()
    if goalcover is None:
        goalcover = list(range(len(masks)))
    def residual(x):
        r = goal
        xx = x
        while xx:
            lsb = xx & -xx
            r ^= masks[lsb.bit_length() - 1]
            xx ^= lsb
        return r
    states = {init_sel: residual(init_sel)}
    best_size, best_x = None, None
    if states[init_sel] == 0:
        best_size, best_x = pop(init_sel), init_sel
    for depth in range(D):
        if time.monotonic() - t0 > budget:
            break
        cand, seeds = {}, []
        for x, r in states.items():
            if r == 0:
                s = pop(x)
                if best_size is None or s < best_size:
                    best_size, best_x = s, x
                    print(f"{log_prefix}[depth {depth:3d}] new best valid size = {s}",
                          flush=True)
                # expansion phase: k consecutive goal-covering kicks
                for _ in range(kick_sample):
                    xk, rk = x, 0
                    for _ in range(rng.choice((1, 2, 2, 3))):
                        g = rng.choice(goalcover)
                        xk ^= 1 << g
                        rk ^= masks[g]
                    cand[xk] = rk
            else:
                gset = set()
                w = r
                while w:
                    lsb = w & -w
                    lst = bl[lsb.bit_length() - 1]
                    gset.update(lst if len(lst) <= cap_per_bit
                                else rng.sample(lst, cap_per_bit))
                    w ^= lsb
                seeds.append((x, r, gset))
        for x, r, gset in seeds:
            for g in gset:
                x2 = x ^ (1 << g)
                if x2 not in cand:
                    cand[x2] = r ^ masks[g]
        if not cand:
            break
        scored = sorted(cand.items(), key=lambda kv: (pop(kv[1]), pop(kv[0])))
        states = dict(scored[:W])
    return best_size, best_x


# ---------------------------------------------------------------- part I

def part1(budget=120.0):
    print("=" * 72)
    print("PART I  (n=2): uniform universe, support cap 2, GF(2)")
    print("=" * 72)
    gadgets, masks, goal, naive, FA, FB, FC = build_universe(2, cap=2)
    def to_names(g):  # universe keys (0-indexed tuples) -> orbit name keys
        fa, fb, fc = g
        return (frozenset(f"A{i+1}{j+1}" for i, j in fa),
                frozenset(f"B{i+1}{j+1}" for i, j in fb),
                frozenset(f"C{i+1}{j+1}" for i, j in fc))
    N = len(gadgets)
    print(f"forms per side: {len(FA)} (4 singletons + 6 pairs);  universe |U| = {N}")
    bl = bit_lists(masks, 64)
    gc = [g for g in range(N) if masks[g] & goal]
    print(f"goal-covering gadgets: {len(gc)} (used for kicks)")

    # coset stats: rank over GF(2)
    rows = []
    for e in range(64):
        rr = 0
        for j, m in enumerate(masks):
            if (m >> e) & 1:
                rr |= 1 << j
        rows.append(rr)
    r = 0
    for c in range(N):
        p_ = next((i for i in range(r, 64) if (rows[i] >> c) & 1), None)
        if p_ is None:
            continue
        rows[r], rows[p_] = rows[p_], rows[r]
        for i in range(64):
            if i != r and (rows[i] >> c) & 1:
                rows[i] ^= rows[r]
        r += 1
    print(f"rank of gadget span = {r}, syzygy dim = {N - r}  (full coset enumeration hopeless -> guided search)")

    sel = 0
    for g in naive:
        sel |= 1 << g
    rng = random.Random(42)
    orbit = orbit_n2()
    print(f"reference: cube-symmetry orbit of Strassen = {len(orbit)} configurations")

    # ---- exact enumeration of tight-cover solutions of weight 6 and 7 ----
    # Tightness: every goal bit needs odd coverage; with total goal incidences
    # exactly 8, weights 6 resp. 7 force coverage profiles (3,1^5)/(2,2,1^4)
    # resp. (2,1^6). Junk (off-goal mask) must XOR to zero: meet-in-middle.
    NONG = (1 << 64) - 1 ^ goal
    goalbits = [p for p in range(64) if (goal >> p) & 1]
    junk = [masks[g] & NONG for g in range(N)]
    cov = [masks[g] & goal for g in range(N)]
    exact1 = {p: [] for p in goalbits}     # gadgets covering exactly goal bit p
    coverm = []                             # gadgets covering >= 2 goal bits
    for g in range(N):
        c = cov[g]
        w = pop(c)
        if w == 1:
            p = (c & -c).bit_length() - 1
            exact1[p].append(g)
        elif w >= 2 and junk[g]:
            coverm.append(g)

    def mitm(bit_lists_, r_, Jt, banned):
        """find tuples picking one gadget from each list with junk XOR == Jt."""
        k = len(bit_lists_)
        if r_ == 0:
            return [((), 0)] if Jt == 0 else []
        h1 = bit_lists_[: k // 2] or [()]
        h2 = bit_lists_[k // 2:]
        L = {}
        for combo in itertools.product(*h1):
            if set(combo) & set(banned) or len(set(combo)) < len(combo):
                continue
            jx = 0
            for g in combo:
                jx ^= junk[g]
            L.setdefault(jx, []).append(combo)
        out = []
        for combo in itertools.product(*h2):
            if set(combo) & set(banned) or len(set(combo)) < len(combo):
                continue
            jx = Jt
            for g in combo:
                jx ^= junk[g]
            for left in L.get(jx, []):
                out.append(left + combo)
        return out

    solutions = set()
    # weight 6, profile (3,1^5)
    for s in (g for g in coverm if pop(cov[g]) == 3):
        rest = [p for p in goalbits if not (cov[s] >> p) & 1]
        for t in mitm([exact1[p] for p in rest], 5, junk[s], (s,)):
            solutions.add(frozenset((s,) + t))
    # weight 6, profile (2,2,1^4)
    for s1 in (g for g in coverm if pop(cov[g]) == 2):
        for s2 in (g for g in coverm if g > s1 and pop(cov[g]) == 2 and not cov[g] & cov[s1]):
            rest = [p for p in goalbits if not ((cov[s1] | cov[s2]) >> p) & 1]
            for t in mitm([exact1[p] for p in rest], 4, junk[s1] ^ junk[s2], (s1, s2)):
                solutions.add(frozenset((s1, s2) + t))
    # weight 7, profile (2,1^6)
    for s in (g for g in coverm if pop(cov[g]) == 2):
        rest = [p for p in goalbits if not (cov[s] >> p) & 1]
        for t in mitm([exact1[p] for p in rest], 6, junk[s], (s,)):
            solutions.add(frozenset((s,) + t))

    w6 = sorted(s for s in solutions if len(s) == 6)
    w7 = sorted(s for s in solutions if len(s) == 7)
    print(f"tight-cover enumeration: weight-6 solutions: {len(w6)}, "
          f"weight-7 solutions: {len(w7)}")
    named7 = {frozenset(to_names(gadgets[j]) for j in s) for s in w7}
    inorb = sum(1 for s in named7 if s in orbit)
    print(f"weight-7 solutions lying in the Strassen cube-orbit ({len(orbit)} configs): {inorb}")
    extra = named7 - orbit
    print(f"weight-7 solutions OUTSIDE the orbit: {len(extra)}")
    for s in list(extra)[:2]:
        for fa, fb, fc in sorted(s):
            print(f"    ({sorted(fa)}) x ({sorted(fb)}) -> ({sorted(fc)})")
    return True


# ---------------------------------------------------------------- part II

def part2(budget=240.0):
    print()
    print("=" * 72)
    print("PART II (n=3): uniform universe, support cap 2, GF(2)")
    print("=" * 72)
    gadgets, masks, goal, naive, FA, FB, FC = build_universe(3, cap=2)
    N = len(gadgets)
    print(f"forms per side: {len(FA)} (9 singletons + 36 pairs);  universe |U| = {N}")
    print(f"tensor space dim = 729; known: 19 <= R(<3,3,3>) <= 23 (Bläser / Laderman); "
          f"naive = {len(naive)} gadgets")
    # coarse flatten lower bound (sanity): A-flatten 9 x 81 over GF(2)
    rows = [0] * 9
    gm = goal
    while gm:
        lsb = gm & -gm
        p = lsb.bit_length() - 1
        ia, rest = divmod(p, 81)
        rows[ia] |= 1 << rest
        gm ^= lsb
    rk, bas = 0, {}
    for row in rows:
        v = row
        while v:
            hb = v.bit_length() - 1
            if hb in bas:
                v ^= bas[hb]
            else:
                bas[hb] = v
                rk += 1
                break
    print(f"coarse GF(2) A-flatten rank = {rk} (weak bound only)")

    bl = bit_lists(masks, 729)
    sel = 0
    for g in naive:
        sel |= 1 << g
    rng = random.Random(7)
    best = len(naive) + 1
    t0 = time.monotonic()
    rounds = 0
    while time.monotonic() - t0 < budget:
        rounds += 1
        bsize, bx = beam_search(masks, goal, sel, bl, budget=20, W=48, D=80, rng=rng,
                                cap_per_bit=120, kick_sample=300,
                                log_prefix=f"  [run {rounds}] ")
        if bsize is not None:
            best = min(best, bsize)
    print(f"search rounds: {rounds}; best solution size found in support<=2 universe: "
          f"{best if best <= len(naive) else 'none (>%d)' % len(naive)}")
    print("interpretation: this measures search quality in the capped universe; "
          "it is NOT a statement about the true rank of <3,3,3>.")
    return best


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    t0 = float(sys.argv[2]) if len(sys.argv) > 2 else 60.0
    if which in ("1", "all"):
        part1(budget=t0)
    if which in ("2", "all"):
        part2(budget=t0)
