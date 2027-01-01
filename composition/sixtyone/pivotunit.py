"""Four integral sites and a simultaneous unit on the square-root order."""

from collections import Counter, defaultdict
from math import gcd

from ..fortyseven.common import past
from ..sixty.choicesbase import emit


def scan(H):
    assert not H % 2
    C = defaultdict(lambda: defaultdict(list))
    for a in range(-H, H + 1):
        for b in range(-H, H + 1):
            for c in range(-H, H + 1):
                if (b - c) % 2 == 0 or (b - c) % 3 == 0:
                    continue
                for d in (
                    [b * c // a]
                    if a and not b * c % a and abs(b * c // a) <= H
                    else range(-H, H + 1, 2)
                    if not a and not b * c
                    else []
                ):
                    if abs(d) > H or d % 2 or a * d != b * c:
                        continue
                    u = d - 4 * a - 2 * c
                    v = b - c
                    g = gcd(u, v) * (1 if v > 0 else -1)
                    sig = tuple(z * (v % 3) % 3 for z in [a, b, c, d])
                    C[u // g, v // g][sig].append((a, b, c, d))
    assert all(len(v) <= 4 for v in C.values())
    return {k: list(v.values()) for k, v in C.items() if len(v) == 4}


from itertools import product


def triple(a, b, c):
    x, y, z = a
    g, h, i = b
    l, m, n = c
    return x * (h * n - i * m) + y * (i * l - g * n) + z * (g * m - h * l)


def trans(s, t, u, v):
    return (s + t + u + v, s - t + u - v, s + t - u - v, s - t - u + v)


M = [1, 0, 0, 4]
V = [0, 4, 4, 8]


def pivot(P):
    rows = [trans(*v) for v in zip(*P)]
    cols = [t[:3] for t in zip(*rows)]
    a, b, c, z = cols
    D = triple(a, b, c)
    if not D or D % 3 == 0:
        return 1, None
    rst = []
    for i in range(3):
        b, c = cols[(i + 1) % 3], cols[(i + 2) % 3]
        m = triple((1, 0, 0), b, c)
        v = triple((0, 1, 1), b, c)
        k = -triple(z, b, c)
        if k % 3 == 0:
            return 1, None
        rst.append((m, v, k))
    polars = [(k * m, k * v, -4 * (m * m + 2 * m * v - 4 * v * v)) for m, v, k in rst]
    if triple(*polars):
        return 2, None
    for x in range(3):
        p, q, r = polars[x]
        a, b, c = polars[(x + 1) % 3]
        det = p * b - q * a
        if det:
            rad = r * b - q * c
            sq = p * c - r * a
            if rad % det or sq % (4 * det):
                return 3, None
            return 4, (D, rst, rad // det, sq // (4 * det))
    raise ValueError(P)


def group(l, first):
    g = defaultdict(list)
    for a, b, c, d in l:
        if first and b < c:
            continue
        g[b % 2, a % 2, int((b - c) % 4 == 3), int((b - c) % 3 == 2)].append(
            (a, b, c, d)
        )
    return g


def search(H):
    C = scan(H)
    total = Counter()
    top = None
    for key, bank in C.items():
        g, h, i, k = [group(l, j == 0) for j, l in enumerate(bank)]
        for f1, f2, f3 in product(g, h, i):
            u, v, w = f1, f2, f3
            count = 2 - u[0] - v[0] - w[0]
            if count not in (0, 1):
                continue
            f4 = (
                count,
                1 ^ u[1] ^ v[1] ^ w[1],
                u[2] ^ v[2] ^ w[2],
                1 ^ u[3] ^ v[3] ^ w[3],
            )
            if f4 not in k:
                continue
            for P in product(g[f1], h[f2], i[f3], k[f4]):
                state, r = pivot(P)
                total[state] += 1
                if r or top is None or state > top[0]:
                    top = [state, key, P, r]
    return [H, len(C), sorted(total.items()), top]


def controls():
    rows = []
    for t in past(60, "bridgewalkpurchase")["order"]:
        P, Q = t["pair_maps"]
        D = t["moments"][0]
        P0 = [trans(*v) for v in zip(*P)]
        M = [
            [sum(x * y for x, y in zip(r, c, strict=True)) for c in zip(*Q)] for r in P0
        ]
        assert M == [
            [t["moments"][i.bit_count() + j.bit_count()] for j in range(4)]
            for i in range(4)
        ]
        rows.append([D, M, [trans(*(v[1] - v[2] for v in bank)) for bank in (P, Q)]])
    return rows


if __name__ == "__main__":
    emit(lambda: {"search": search(48), "controls": controls()})
