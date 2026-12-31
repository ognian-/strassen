"""First surviving edge types with common multiplicities and inverse tests."""

from itertools import product

from ._pairprobe import restrictions


def masks(t):
    if t == 0:
        for i in [0, 1]:
            yield (1 - i, i, 1, i, 1, 0, i, 1 - i, 0, 1, 1 - i, 1, 1 - i, i, 2)
    if t == 3:
        for x in range(3):
            for y in range(x + 1):
                a = 2 * (x - y)
                if 2 - 2 * x + y < 0:
                    continue
                for l in range(a + 1):
                    for r in range(5 - a):
                        for b in product(range(a + 1), repeat=5):
                            if sum(b) != a:
                                continue
                            v = (
                                l,
                                r,
                                2 - x,
                                4 - a - r,
                                2 - x,
                                b[0],
                                2 - 2 * x + y,
                                a - l,
                                b[1],
                                x,
                                b[2],
                                x,
                                b[3],
                                y,
                                b[4],
                            )
                            assert sum(v) == 10
                            yield v


def scalar(t, q):
    # Basis column of the linear combination of the four observed blocks.
    w = [sum(1 << j for j in range(2) if q >> (j * 2 + i) & 1) for i in range(2)]
    a = [h << (2 * i) for i in range(3) for h in w]
    if q >> t & 1:
        a[0] ^= 4
    direct = {0: 0}
    dual = {0: 0}
    for i, c in enumerate(a):
        if c not in direct:
            direct.update({x ^ c: t ^ (1 << i) for x, t in direct.items()})
    for i in range(6):
        d = sum(((c >> i) & 1) << j for j, c in enumerate(a))
        if d not in dual:
            dual.update({x ^ d: t ^ (1 << i) for x, t in dual.items()})
    return len(direct).bit_length() - 1, direct, dual


def span(cols):
    D = {}
    for i, x in enumerate(cols):
        y = 1 << i
        while x:
            t = x.bit_length() - 1
            if t not in D:
                D[t] = (x, y)
                break
            a, b = D[t]
            x ^= a
            y ^= b
    return D


def solve(D, x):
    y = 0
    while x:
        t = x.bit_length() - 1
        if t not in D:
            return -1
        a, b = D[t]
        x ^= a
        y ^= b
    return y


def part(t, s):
    u = next(i for i in range(4) if (s >> i) & 1)

    def mapped(q):
        if q >> u & 1:
            q ^= s
        a = (q & ((1 << u) - 1)) | ((q >> (u + 1)) << u)
        x, y, z = a & 1, a >> 1 & 1, a >> 2 & 1
        return [z * 2 + y * 4, z + x * 4, y + x * 2]

    def data(i, j):
        if i // 2 == j // 2:
            return 1 << (2 * (i % 2) + j % 2)
        return 1 << t if (i, j) == (2, 0) else 0

    M = [
        sum(mapped(data(i, j))[k] << (3 * i) for i in range(6))
        for j in range(6)
        for k in range(3)
    ]
    H = [sum((x >> k & 1) << j for j, x in enumerate(M)) for k in range(18)]
    return mapped, span(M), span(H)


def filt(T, K, s, U):
    for j in K:
        if j == s:
            continue
        f, D, H = T[j]
        W = f(s)
        rows = [(x, i) for i, x in enumerate(W) if x]
        A = {
            i: {
                x: solve(J, sum(x << (3 * h) for h in range(6) if i >> h & 1))
                for x, r in rows
            }
            for i in {u for u, v in U}
            for J in [D]
        }
        B = {
            i: [sum(x << (3 * h) for h in range(6) if i >> h & 1) for x, r in rows]
            for i in {v for u, v in U}
        }
        U = [
            (u, v)
            for u, v in U
            if all(solve(H, w) >= 0 for w in B[v])
            and all(
                A[u][x] >= 0
                and all(
                    (A[u][x] & z).bit_count() % 2 == (x >> r & 1)
                    for z, (_, r) in zip(B[v], rows)
                )
                for x, i in rows
            )
        ]
        if not U:
            return []
    return U


def price(t, q, s):
    return sum(a for i, a in enumerate(s, 1) if (q & i).bit_count() % 2) - t[q][0]


def allowed(t, s, K, equalities):
    U = [u for u in range(1, 64) if all(u in t[q][1] for q in K)]
    V = [v for v in range(1, 64) if all(v in t[q][2] for q in K)]
    return [
        (u, v)
        for u in U
        for v in V
        if all((v & t[q][1][u]).bit_count() % 2 for q in K)
        and all(u in t[q][1] or v in t[q][2] for q in equalities)
    ]


def survey(index, rref):
    labels, R = rref
    T = {i: scalar(index, i) for i in range(1, 16)}
    extra = {s: part(index, s) for s in T}
    values = []
    n = 0
    for m in masks(index):
        b = [m[i - 1] for i in labels] + [0] * 4 + [-1]
        assert sum(b) == 9 and all(
            sum(x * y for x, y in zip(row, b, strict=True)) == 0 for row in R
        )
        n += 1
        gaps = {i: price(T, i, m) for i in T}
        if min(gaps.values()) < 0:
            continue
        J = {q: 20 - 2 * m[q - 1] - len(B[1]) for q, B in extra.items()}
        witnesses = []
        joint = None
        if min(J.values()) >= 0:
            choices = {}
            masks_of = {}
            checks = [q for q in J if J[q] == 0]
            for i, num in enumerate(m, 1):
                if not num:
                    continue
                k = [q for q in T if (q & i).bit_count() % 2 and gaps[q] == 0]
                h = [q for q in T if (q & i).bit_count() % 2 and gaps[q] == 1]
                before = allowed(T, i, k, [])
                middle = allowed(T, i, k, h)
                final = filt(extra, checks, i, middle) if checks and middle else middle
                witnesses.append([i, num, len(before), len(middle), len(final)])
                if not final:
                    break
                choices[i] = final
                masks_of[i] = k
            else:
                slots = [i for i, num in enumerate(m, 1) for _ in range(num)]
                joint = restrictions(T, masks_of, slots, choices)
        values.append([m, min(J.values()), witnesses, joint])
    return {
        "candidates": n,
        "kept": values,
        "skew": [len(z[1]) for z in extra.values()],
    }


def exterior():
    a, b = list(masks(0))
    c = [
        (0, 0, 1, 0, 1, 0, 1, 0, 0, 0, 0, 0, 0, 0, 1),
        (0, 0, 1, 0, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 1),
        (0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 1, 1, 0, 1),
        (0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 1, 0, 1, 1),
    ]
    T = {i: scalar(0, i) for i in range(1, 16)}
    out = []
    for i in T:
        f = 1 + (i in [6, 7, 9, 11, 13, 14])
        d = [
            int(bool((i >> j & 1) and not i >> (j ^ 1) & 1 and not i >> (j ^ 2) & 1))
            for j in range(4)
        ]
        out.append(
            [
                i,
                price(T, i, a),
                price(T, i, b),
                [price(T, i, m) + T[i][0] - f - y for m, y in zip(c, d)],
            ]
        )
    return out


def run(times=None, inputs=None):
    from ._paritywalk import run as parity
    from ._pivotrows import ledgers

    L = ledgers()
    return {
        "ledgers": L,
        "zero": exterior(),
        "search": [survey(i, k) for i, k in zip([0, 3], L)],
        "parity": parity(),
    }
