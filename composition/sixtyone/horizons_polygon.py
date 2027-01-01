"""Travel under physical losses on six and seven vertices plus a third write."""

from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations, permutations, product

import numpy as np

from ..sixty.horizons_polygon import code, panels
from .horizons import emit


def routes(d, last):
    def canonical(R):
        return min(
            tuple(sorted(tuple(q.index(t) for t in s) for s in R))
            for v in R
            for q in (v + end for end in permutations(set(range(d)) - set(v)))
        )

    bank = {}
    for b in range(1, last + 1):
        for w in product(range(d - 1), repeat=b):
            if d - 3 not in w:
                continue
            p = list(range(d))
            R = {tuple(p[:-2])}
            for i in w:
                p[i], p[i + 1] = p[i + 1], p[i]
                R.add(tuple(p[:-2]))
            bank.setdefault(canonical(R), w)
    for Q in sorted(bank, key=len, reverse=True):
        if Q not in bank:
            continue
        for i in range(2, len(Q)):
            for R in combinations(Q, i):
                bank.pop(canonical(R), None)
    return list(bank.values())


def laws(d, w, home):
    p = list(range(d))
    P = list(permutations(p))
    ix = {z: i for i, z in enumerate(P)}
    n = len(P)
    swaps = []
    for i, j in combinations(range(d), 2):
        for r, v in enumerate(P):
            u = list(v)
            u[i], u[j] = u[j], u[i]
            if ix[tuple(u)] > r:
                swaps.append((r, ix[tuple(u)]))
    lookup = [home]
    for i in w:
        p[i], p[i + 1] = p[i + 1], p[i]
        o = [ix[tuple(v[j] for j in p)] for v in P]
        if len(home.T) > n:
            o.extend([i + n for i in o])
        lookup.append(home[:, o])
    # Masks have dates 2,...,d, the last being the terminal count.
    G = {
        (r, k): a[k]
        for r, a in enumerate(lookup)
        for k in range(1 << (d - 1))
        if k.bit_count() <= 3
    }
    return G, np.array(swaps, np.int32)


def price(G, pairs, cap):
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
    packed = np.packbits(
        np.vstack([D >= j for j in (1, 2, 3)]), axis=0, bitorder="little"
    )
    rows = {}
    for i, z in enumerate(np.ascontiguousarray(packed.T)):
        rows.setdefault(int.from_bytes(z, "little"), i)
    keep = []
    for x in sorted(rows, key=lambda y: (y.bit_count(), y)):
        if not any((y & x) == y for y in keep):
            keep.append(x)
    witness = [rows[x] for x in keep]
    D = D[:, witness]
    if not np.all(D.max(0)):
        return None
    fees = [k.bit_count() for r, k in groups]
    gain = [
        tuple(
            int.from_bytes(np.packbits(v >= j, bitorder="little"), "little")
            for j in (1, 2, 3)
        )
        for v in D
    ]
    options = [[int(i) for i in np.flatnonzero(row)] for row in D.T]
    pivots = sorted(range(len(witness)), key=lambda i: len(options[i]))

    @lru_cache(None)
    def minimum(x, y, z):
        need = x or y or z
        if not need:
            return 0, ()
        j = next(i for i in pivots if need >> i & 1)
        best = None
        for i in options[j]:
            A, B, C = gain[i]
            v, r = minimum(
                x & ~A, (y & ~A) | (x & A & ~B), (z & ~A) | (y & A & ~B) | (x & B & ~C)
            )
            item = v + fees[i], (groups[i], *r)
            if best is None or item < best:
                best = item
        return best

    v, r = minimum((1 << len(witness)) - 1, 0, 0)
    size = minimum.cache_info().currsize
    minimum.cache_clear()
    return {"columns": v, "orders": r, "pairs": pairs[witness].tolist(), "steps": size}


def damage(G, r):
    sites = [
        (i, 1 << j)
        for i, (_, k) in enumerate(r)
        for j in range(k.bit_length())
        if k >> j & 1
    ]
    fail = set()
    for f in combinations(sites, 2):
        V = list(r)
        for i, e in f:
            a, b = V[i]
            V[i] = a, b ^ e
        A = np.ascontiguousarray(np.array([G[g] for g in V], np.int16).T)
        Y = A.view(np.dtype((np.void, 2 * A.shape[1]))).ravel()
        z = np.argsort(Y, kind="stable")
        m = Y[z]
        for j in np.flatnonzero(m[:-1] == m[1:]):
            fail.add((int(z[j]), int(z[j + 1])))
    return sorted(fail)


def tour(n, mark, home, k):
    best = {2: None, 3: None}
    bill = []
    for w in routes(n - 1, k):
        G, pairs = laws(n - 1, w, home)
        assert len(pairs) == (600 if n == 6 else 5400)
        data = []
        for cap in (2, 3):
            lower = price(G, pairs, cap)
            q = lower
            row = []
            extra = []
            while q:
                errors = damage(G, q["orders"])
                row.append([q["columns"], len(errors)])
                if not errors:
                    break
                extra.extend(errors)
                q = price(G, np.vstack([pairs, extra]), cap)
            if q:
                if not best[cap] or q["columns"] < best[cap][0]:
                    best[cap] = [q["columns"], w]
                data.append([row, q])
            else:
                data.append([row, None])
        bill.append([w, data])
    return {"n": n, "protocol": mark, "crossings": k, "trials": bill, "best": best}


def travel():
    out = []
    for n in (6, 7):
        m = 120 if n == 6 else 720
        for mark in (False, "blind"):
            V = panels(n, mark)
            A = np.stack([V[0, j] for j in range(1 << (n - 2))])
            for half in [False, True] if mark else [True]:
                mode = (bool(mark)) if half else "blind"
                for k in [3] if n == 6 else [2, 3]:
                    out.append(tour(n, mode, A[:, :m] if half else A, k))
    return out


def midstream(early, late, when):
    """Adapt LX's common translation price to an extra hidden zero."""
    from math import gcd

    H, F = defaultdict(set), defaultdict(set)

    def low(y):
        return tuple(v % 2 for v in y)

    def erase(x, i):
        return tuple(v if j != i else 0 for j, v in enumerate(x))

    for x in code.legal(4):
        for i, j, h in product(range(4), repeat=3):
            A = erase(x, i)
            if when == "first":
                A = erase(A, h)
            Y = erase(A, j)
            if when == "last":
                Y = erase(Y, h)
            u = low(A)
            p = (i,) if early else ()
            H[u, p].add(low(x))
            a, b, c, d = u
            w = (a, b, c if c == d else 2 + d)
            F[Y, w + p + ((j,) if late else ())].add(x)

    def prefix(key):
        _, (a, b, t, *p) = key
        v = (t, t) if t < 2 else (3 - t, t - 2)
        return (a, b, *v), tuple(p[: int(early)])

    # Compare child demands under shared quarter-turn action.
    demands = defaultdict(Counter)
    loads = defaultdict(Counter)
    for pos, Z in F.items():
        obs = prefix(pos)
        assert prefix(code.rot(pos, 4)) == code.rot(obs, 2)
        assert H[obs] >= set(map(low, Z))
        loads[obs] |= Counter(map(low, Z))
        for a in set(map(low, Z)):
            r = max(code.period(pos, 4), code.period((a, ()), 2))
            counts = Counter(
                max(1, code.period((x, ()), 4) // r) for x in Z if low(x) == a
            )
            for d, z in counts.items():
                assert z % d == 0
                req = demands[obs, a]
                req[r, d] = max(req[r, d], z // d)
    ordinary = [sorted(s.values(), reverse=True) for s in loads.values()]
    kids = [
        max(t[i] for t in ordinary if len(t) > i)
        for i in range(max(map(len, ordinary)))
    ]
    c0 = code.price(H, 2)
    c1 = code.price(F, 4)
    m = c0["equivariant"][0]
    best = None
    keys = [(1, 1), (1, 2), (1, 4), (2, 1), (2, 2), (4, 1)]
    for c in range(m // 4 + 1):
        for b in range((m - 4 * c) // 2 + 1):
            cycles = [1] * (m - 2 * b - 4 * c) + [2] * b + [4] * c
            tags = [(i, t) for i, r in enumerate(cycles) for t in range(r)]
            states = {tuple([0] * 6 * len(cycles))}
            for obs, Z in H.items():
                r = code.period(obs, 2)
                if obs != min(code.rot(obs, 2, t) for t in range(r)):
                    continue
                choices = set()
                for selected in permutations(tags, len(Z)):
                    labels = dict(zip(sorted(Z), selected, strict=True))
                    R = [0] * 6 * len(cycles)
                    for a, (i, t) in labels.items():
                        if labels[code.rot((a, ()), 2, r)[0]] != (
                            i,
                            (t + r) % cycles[i],
                        ):
                            break
                        for z, u in demands[obs, a].items():
                            j = 6 * i + keys.index(z)
                            R[j] = max(R[j], u)
                    else:
                        choices.add(tuple(R))
                states = {
                    tuple(max(x, y) for x, y in zip(u, v, strict=True))
                    for u, v in product(states, choices)
                }
                if not states:
                    break
            for need in states:
                plan = []
                for i, l in enumerate(cycles):
                    g = need[6 * i : 6 * i + 6]
                    offers = []
                    for f in product(
                        *(range(1 + max(g) if t * l <= 4 else 1) for t in (1, 2, 4))
                    ):
                        if all(
                            sum(
                                q * gcd(t, r // l)
                                for q, t in zip(f, (1, 2, 4), strict=True)
                                if t // gcd(t, r // l) == d
                            )
                            >= n
                            for (r, d), n in zip(keys, g, strict=True)
                            if n
                        ):
                            offers.append(
                                [
                                    sum(
                                        x * t * l
                                        for x, t in zip(f, (1, 2, 4), strict=True)
                                    ),
                                    l,
                                    f,
                                ]
                            )
                    plan.append(min(offers))
                answer = [sum(a[0] for a in plan), plan]
                if best is None or answer < best:
                    best = answer
    return {
        "named": [early, late],
        "ordinary": [len(kids), c1["ordinary"], sum(kids), kids],
        "transport": [m, c1["equivariant"][0], *best],
        "events": [len(H), len(F)],
    }


def run():
    return {
        "extra": {
            t: [midstream(i, j, t) for i, j in product((False, True), repeat=2)]
            for t in ("first", "last")
        },
        "travel": travel(),
    }


if __name__ == "__main__":
    emit(run)
