"""Column prices, linked translations, coefficient erasures and anonymous additions."""

from collections import Counter, defaultdict
from functools import cache
from itertools import combinations, pairwise, permutations, product
from math import gcd, prod
from time import process_time

import numpy as np

from ..fiftyeight import _rightsets_chain as code

V = (2, 3, 5, 7, 11, 13, 17, 19)


def steps(n):
    v = V[:n]
    p = prod(v)
    index = np.arange(prod(q - 1 for q in v), dtype=np.int32)
    a = []
    for q in v:
        a.append((index % (q - 1) + 1) * (p // q))
        index = index // (q - 1)
    return p, [(x - y) % p for x, y in zip(a, a[1:] + a[:1], strict=True)]


def path(p, E, q):
    u = E[0].copy()
    result = []
    for j in q[:-1]:
        u += E[j]
        result.append((u // p).astype("b"))
    return result


def law(H, m):
    x = 0
    for j, row in enumerate(H):
        if m >> j & 1:
            x = x * 8 + row.astype(np.int32)
    a, b = np.unique(x, return_counts=True)
    return tuple(zip(a.tolist(), b.tolist(), strict=True))


def home(n, mark):
    p, E = steps(n)
    if mark:
        E = [x[E[0] < p // 2] for x in E]
    laws = {}
    full = (1 << (n - 2)) - 1
    for q in permutations(range(1, n)):
        H = path(p, E, q)
        L = [law(H, m) for m in range(1, full + 1)]
        assert laws.setdefault(L[-1], [(), *L]) == [(), *L]
    K = list(laws.values())
    needs = {}
    for i, j in combinations(range(len(K)), 2):

        @cache
        def dist(m, i=i, j=j):
            if K[i][m] == K[j][m]:
                return 0
            return 1 + min(dist(m ^ 1 << l) for l in range(n - 2) if m >> l & 1)

        needs.setdefault(tuple(dist(m) for m in range(full + 1)), [i, j])

    def minimum(size):
        groups = tuple(m for m in range(1, full + 1) if m.bit_count() <= size)
        rows = sorted({tuple(row[m] for m in groups) for row in needs}, key=sum)
        if not rows:
            return (0, (), 0, 1)
        if rows[0] == (0,) * len(groups):
            return None
        keep = []
        for u in rows:
            if not any(all(a <= b for a, b in zip(w, u, strict=True)) for w in keep):
                keep.append(u)

        @cache
        def price(target):
            if not any(target):
                return (0, ())
            k = min(
                (j for j, t in enumerate(target) if t),
                key=lambda j: sum(bool(x) for x in keep[j]),
            )
            ans = []
            for l, m in enumerate(groups):
                if not keep[k][l]:
                    continue
                q, t = price(
                    tuple(max(0, x - y[l]) for x, y in zip(target, keep, strict=True))
                )
                ans.append((q + m.bit_count(), (m, *t)))
            return min(ans)

        a, b = price((3,) * len(keep))
        # Verify every pair of deleted physical columns directly.
        possible = [(i, j) for i, m in enumerate(b) for j in range(n - 2) if m >> j & 1]
        for (i, u), (j, v) in combinations(possible, 2):
            proj = list(b)
            proj[i] ^= 1 << u
            proj[j] ^= 1 << v
            assert len({tuple(k[z] for z in proj) for k in K}) == len(K)
        return a, b, len(keep), price.cache_info().currsize

    return [n, mark, len(K), len(needs), *[minimum(j) for j in range(1, n - 1)]]


def paid(n, t):
    # Winding class after each complete run from 4 on. Compress by current endpoint.
    V0 = V[:n]
    p = prod(V0)
    A = Counter()
    changed = 0
    for z in product(*(range(1, q) for q in V0[:5])):
        c = [x * (p // q) for x, q in zip(z, V0, strict=False)]
        b = [(u - v) % p for u, v in pairwise(c)]
        if b[0] >= p // 2:
            continue
        dates = []
        for x, y in ((2, 3), (3, 2)):
            row = [b[0], b[x], b[1], b[y]] if t == 1 else [b[0], b[x], b[y], b[1]]
            dates.append(tuple(sum(row[:i]) // p for i in range(2, 5)))
        if dates[0][0] != dates[1][0]:
            changed += 1
        A[(c[4], *dates)] += 1
    for q in V0[5:]:
        B = Counter()
        for (c, a, b), count in A.items():
            for j in range(1, q):
                z = j * (p // q)
                inc = (((p // 2 - c) % p) + ((c - z) % p)) // p
                B[(z, (*a, a[-1] + inc), (*b, b[-1] + inc))] += count
        A = B
    assert sum(A.values()) * 2 == prod(q - 1 for q in V0)
    H = []
    for i in (1, 2):
        law = Counter()
        for z, count in A.items():
            law[z[i]] += count
        H.extend(
            [
                law,
                Counter(
                    {
                        tuple(j + 1 - x for j, x in enumerate(v)): c
                        for v, c in law.items()
                    }
                ),
            ]
        )

    def view(D, mask):
        result = Counter()
        for z, k in D.items():
            result[tuple(x for j, x in enumerate(z) if mask >> j & 1)] += k
        return result

    responses = {}
    for mask in range(1, 1 << (n - 2)):
        if mask.bit_count() > 2 and mask + 1 != 1 << (n - 2):
            continue
        tables = [view(h, mask) for h in H]
        gap = max(
            (abs(tables[0][z] - tables[2][z]) for z in set(tables[0]) | set(tables[2])),
            default=0,
        )
        responses[str(mask)] = [gap, len({tuple(sorted(v.items())) for v in tables})]
    least = min((int(m).bit_count(), int(m)) for m, k in responses.items() if k[1] == 4)
    return [
        n,
        t,
        p,
        changed * prod(q - 1 for q in V0[5:]),
        least,
        responses,
        [sorted(h.items()) for h in H[::2]],
    ]


def price(n, letters, d):
    units = [u for u in range(n) if gcd(n, u) == 1]
    pool = defaultdict(set)

    def pin(x, y):
        return tuple(gcd(n, v) for v in (x, y, x + y, x - y))

    for x in range(n):
        for y in range(n):
            pool[pin(x, y)].add(min((u * x % n, u * y % n) for u in units))
    tied = [
        (x, y, u, v)
        for rows in pool.values()
        for (x, y), (u, v) in combinations(sorted(rows), 2)
    ]

    @cache
    def mark(a, b, c, h):
        return sum(
            1 << j
            for j, (x, y, u, v) in enumerate(tied)
            if pin(a * x + b * y, c * x + h * y) != pin(a * u + b * v, c * u + h * v)
        )

    hit = (1 << len(tied)) - 1
    start = (1, 0, 0, 1)
    Q = [(start, (hit,) * d, "")]
    visited = set()
    for pos, state, w in Q:
        if not state[-1]:
            return [len(pool), len(tied), w, len(visited)]
        a, b, c, h = pos
        nxt = (
            (a + 1, b, c, h),
            (a, b, c, h + 1),
            (0, 0, c, h),
            (a, b, 0, 0),
            (c, h, a, b),
        )
        for l, y in zip(letters, nxt, strict=False):
            m = mark(*y)
            track = tuple(
                s & ~m | b & m for s, b in zip(state, (0, *state[:-1]), strict=True)
            )
            if (y, track) not in visited:
                Q.append((y, track, w + l))
                visited.add((y, track))
    raise RuntimeError("no winner")


def arc_profiles():
    results = []
    for count, named in product((2, 3), (False, True)):
        F, H = defaultdict(set), defaultdict(set)
        for x in code.legal(4):
            for mask in product(range(4), repeat=count):
                y = tuple(0 if k in mask else v for k, v in enumerate(x))
                p = mask if named else ()
                F[y, p].add(x)
                H[tuple(t % 2 for t in y), p].add(tuple(t % 2 for t in x))
        early = code.price(H, 2)["equivariant"][0]
        results.append(
            [
                count,
                named,
                code.succession(F),
                [
                    early,
                    code.price(F, 4)["equivariant"][0],
                    code.translate(H, F, early)["equivariant_succession"][0],
                ],
            ]
        )
    return results


def gap():
    # Order-preserving seed coordinates are bits 01,10,00 of each square.
    Z = [x + 4 * y for x in range(3) for y in range(3)]
    H = [
        {z for z in Z if (z & m).bit_count() % 2 == j}
        for m in range(1, 16)
        for j in range(2)
    ]
    cap = max(
        sum(2 ** (4 * (z in u) + 2 * (z in v)) for z in Z)
        for i, u in enumerate(H)
        for j, v in enumerate(H)
        if i != j
    )
    assert cap == 297
    from math import isqrt

    def high(p):
        return all(p % q for q in range(2, isqrt(p) + 1))

    candidates = [
        p
        for p in range(298, 1025)
        if high(p) and (abs(p - 320) <= 5 or abs(p - 384) <= 3 or abs(p - 512) == 1)
    ]
    assert candidates == [317, 383]
    orders = [(1, 2, 3, 5, 10, 15, 30, 45, 90, 180, q) for q in (179, 181)]
    orders.extend(
        [
            (1, 2, 3, 5, 10, 20, 40, 80, 160, 320, 317),
            (1, 2, 3, 6, 12, 24, 48, 96, 192, 384, 383),
        ]
    )
    witness = []
    for row in orders:
        assert max(row[:-1]) < 2 * row[-1] and all(x % row[-1] for x in row[:-1])
        edges = []
        for i, v in enumerate(row[1:], 1):
            edges.append(
                next(
                    (j, k, s)
                    for j, k in product(range(i), repeat=2)
                    for s in (1, -1)
                    if row[j] + s * row[k] == v
                )
            )
        witness.append([row, edges])
    return {
        "planes": sorted(Counter(map(len, H)).items()),
        "pair": cap,
        "witness": witness,
    }


def run(times, inputs):
    result = {}
    for name, f in [
        ("paid", lambda: [paid(n, t) for n, t in product((7, 8), (1, 2))]),
        (
            "mixed",
            lambda: [
                [n, s, d, price(n, s, d)]
                for n in (35, 36, 60, 70)
                for s in ("xy", "xyab", "xyabS")
                for d in (1, 2, 3)
            ],
        ),
        ("profiles", arc_profiles),
        ("gap", gap),
        ("home", lambda: [home(n, t) for n in (4, 5, 6) for t in (False, True)]),
    ]:
        begin = process_time()
        result[name] = f()
        times[name] = process_time() - begin
    return result
