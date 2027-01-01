"""Closing the fifth crossing by distances on the six travelling positions."""

from collections import Counter
from functools import lru_cache
from itertools import combinations, permutations

import numpy as np

from ..sixtyone import horizons_polygon as P
from ..sixtyone.horizons_stocks import old
from ._write import emit

PAIRS = tuple(combinations(range(6), 2))
F = (1 << 15) - 1


def split(w):
    # Prefix cuts must separate every transposition three times.
    p = list(range(6))
    moves = {}
    for t, i in enumerate((-1, *w)):
        if t:
            p[i], p[i + 1] = p[i + 1], p[i]
        for j in range(1, 5):
            A = set(p[:j])
            M = sum(((a in A) ^ (b in A)) << k for k, (a, b) in enumerate(PAIRS))
            moves.setdefault(M, []).append((t, j - 1))
    D = list(moves)
    opt = sorted(
        [(j, [x for x in D if x >> j & 1]) for j in range(15)], key=lambda p: len(p[1])
    )

    @lru_cache(None)
    def minfee(x, y, z):
        if not z:
            return 0
        T = next(v for j, v in opt if z >> j & 1)
        return 1 + min(
            (minfee(x & ~k, (y & ~k) | x, (z & ~k) | y) for k in T), default=100
        )

    v = minfee(F, F, F)
    minfee.cache_clear()
    return v


def laws(w, home):
    orders = list(permutations(range(6)))
    ids = {v: j for j, v in enumerate(orders)}
    p = list(range(6))
    rows = {}
    for t, j in enumerate((-1, *w)):
        if t:
            p[j], p[j + 1] = p[j + 1], p[j]
        ix = [ids[tuple(v[i] for i in p)] for v in orders]
        if home.shape[1] == 1440:
            ix += [a + 720 for a in ix]
        for k in range(32):
            if k.bit_count() <= 3:
                rows[t, k] = home[k, ix]
    return rows


def price(G, pairs, cap, target):
    # Transposition rows only. Pack scores as aligned bytes before dominance.
    a, b = pairs.T
    weights = {}
    for (r, k), v in G.items():
        if k.bit_count() > cap:
            continue
        if not k:
            weights[r, 0] = np.zeros(len(a), np.int8)
        else:
            weights[r, k] = (v[a] != v[b]) * (
                1
                + np.minimum.reduce(
                    [
                        weights[r, k ^ (1 << j)]
                        for j in range(k.bit_length())
                        if k >> j & 1
                    ]
                )
            )
    book = {}
    for g, v in sorted(weights.items(), key=lambda z: z[0][1].bit_count()):
        if np.any(v):
            book.setdefault(v.tobytes(), g)
    groups = list(book.values())
    D = np.array([weights[g] for g in groups])
    # Restrict to undominated comparisons and a lower-bound test.
    seen = {}
    pack = np.packbits(
        np.vstack([D >= j for j in (1, 2, 3)]), axis=0, bitorder="little"
    )
    for j, w in enumerate(pack.T.copy()):
        seen.setdefault(int.from_bytes(w, "little"), j)
    keep = []
    for x in sorted(seen, key=lambda k: (k.bit_count(), k)):
        if not any((y & x) == y for y in keep):
            keep.append(x)
            if len(keep) == 24:
                break
    witnesses = [seen[x] for x in keep]
    B = D[:, witnesses]
    if not B.max(0).all():
        return 90
    gain = [
        tuple(
            int.from_bytes(np.packbits(v >= j, bitorder="little"), "little")
            for j in (1, 2, 3)
        )
        for v in B
    ]
    opt = [np.flatnonzero(row).tolist() for row in B.T]
    pivots = sorted(range(len(witnesses)), key=lambda i: len(opt[i]))
    fees = [k.bit_count() for r, k in groups]

    @lru_cache(None)
    def solve(x, y, z, budget):
        if budget < 0 or (x and budget < 3) or (y and budget < 2) or (z and budget < 1):
            return False
        left = x or y or z
        if not left:
            return True
        j = next(i for i in pivots if left >> i & 1)
        for i in opt[j]:
            A, U, C = gain[i]
            if solve(
                x & ~A,
                (y & ~A) | (x & A & ~U),
                (z & ~A) | (y & A & ~U) | (x & U & ~C),
                budget - fees[i],
            ):
                return True
        return False

    result = int(not solve((1 << len(witnesses)) - 1, 0, 0, target - 1))
    solve.cache_clear()
    return result


def run():
    oldt = old(62, "horizons_travel")
    walks = P.routes(6, 5)
    lower = [split(w) for w in walks]
    pop = {}
    for j, w in enumerate(permutations(range(6))):
        pop[w] = j
    pairs = []
    for a, b in PAIRS:
        for w, i in pop.items():
            z = list(w)
            z[a], z[b] = z[b], z[a]
            if pop[tuple(z)] > i:
                pairs.append([i, pop[tuple(z)]])
    pairs = np.array(pairs)
    out = {}
    for marked in ("blind", False):
        A = P.panels(7, marked)
        X = np.array([A[0, i] for i in range(32)])
        assert len(set(A[0, 16][:720])) == 1
        q = oldt["trips"][1 if marked else 2]
        upper = {}
        for c in (2, 3):
            cost, w = q["best"][str(c)]
            orders = q[f"orders{c}"]
            w = w + [0]
            G = laws(w, X)
            assert not P.damage(G, list(map(tuple, orders)))
            upper[c] = [cost, w, orders]
        trials = []
        print(marked, flush=True)
        for w, v in zip(walks, lower, strict=True):
            if v >= upper[2][0]:
                continue
            G = None
            row = []
            for c in (3, 2):
                if v >= upper[c][0]:
                    continue
                if G is None:
                    G = laws(w, X)
                T = (
                    G
                    if v + 1 < upper[c][0]
                    else {k: h for k, h in G.items() if k[1] < 16}
                )
                for stride in (31, 1):
                    z = price(T, pairs[::stride], c, upper[c][0])
                    if z:
                        break
                row.append([c, z, stride])
                if not z:
                    print("open", marked, w, c, flush=True)
                if z and upper[3][0] == upper[2][0]:
                    break
            trials.append([w, v, row])
        out[str(marked)] = {"upper": upper, "trials": trials}
    return {"routes": len(walks), "cuts": Counter(lower), "arms": out}


if __name__ == "__main__":
    emit(run)
