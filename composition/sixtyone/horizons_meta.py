"""Partial completion under repeated components and compressed slots."""

import tempfile
from collections import Counter
from itertools import product
from pathlib import Path
from subprocess import run as invoke

from ..fiftyfour import opposite
from ..sixty import horizons_meta as base
from .horizons import emit


def script(t):
    maps = opposite.maps()
    rows = []
    for k in base.old(58, "horizons")["pivots"][str(t)]["probes"]:
        o, j = divmod(k, 9)
        if j not in (3, 4, 5):
            continue
        L, P, _Q = maps[j]
        perm = [(i // 2 + 2 * (i % 2) if o >= 4 else i) ^ (o % 4) for i in range(4)]
        L = L[perm]
        if o >= 4:
            L = L.transpose(0, 2, 1)
        packed = [sum(int(x) << i for i, x in enumerate(row)) for r in L for row in r]
        rows.append([t, k, len(L[0]), len(P), *packed])
    rows.append([t, -1, 0, 0])
    return "".join(" ".join(map(str, row)) + "\n" for row in rows)


def state(row):
    s, h, u, v, m, z = row
    f = h & 15
    g = h >> 4
    key = 0
    for i in range(4):
        for j in range(4):
            if (f >> i) & (g >> j) & 1:
                key |= s << (4 * (4 * i + j))
    f |= u << 4
    g |= v << 4
    for i in range(4):
        k = 0
        for j in range(m):
            k ^= (u >> (2 * j + i // 2)) & (v >> (2 * j + i % 2)) & 1
        key |= (k * s) << (64 + 4 * i)
    n = 4 + 2 * m
    cnt = []
    for i in range(4):
        h = z % 5
        z //= 5
        a, b, d = ((0, 0, 0), (1, 0, 1), (0, 1, 1), (1, 1, 1), (1, 2, 2))[h]
        if h == 3:
            key |= (s & ((1 << i) | (1 << (i ^ 3)))) << (80 + 4 * i)
        f |= a << n
        g |= b << n
        cnt.append(d)
        n += d
    return s, m, cnt, key | (1 << (95 + s)), f, g


def target(t, counts, m, z):
    p = base.target(t, ())
    a = sum(p[i][j] << (4 * (4 * i + j)) for i in range(4) for j in range(4))
    a |= sum(((m % 2) << i) << (64 + 4 * i) for i in range(4))
    a |= sum(((n % 2) << i) << (80 + 4 * i) for i, n in enumerate(counts))
    return a | sum((v % 2) << (96 + i) for i, v in enumerate(z))


def basis(rows):
    a = {}
    for x in rows:
        while x:
            t = x.bit_length() - 1
            if t not in a:
                a[t] = x
                break
            x ^= a[t]
    return a


def dual(P):
    Z = []
    for j in range(111):
        if j in P:
            continue
        v = 1 << j
        for i, k in sorted(P.items()):
            v |= ((v & k).bit_count() % 2) << i
        Z.append(v)
        assert not any((v & x).bit_count() % 2 for x in P.values())
    return Z


def gate(t, rows, m, counts):
    G = [
        x
        for s, w, c, x, f, g in rows
        if w <= m and all(u <= v for u, v in zip(c, counts, strict=True))
    ]
    B = basis(G)
    return {
        "passed": len(G),
        "rank": len(B),
        "local": len(basis(x & ((1 << 64) - 1) for x in G)),
        "forbidden": dual(B),
        "labels": sorted({x.bit_length() - 96 for x in G}),
    }


def check(k, t, raw):
    from ..sixty.horizons_subtract import visible

    s, m, c, _x, f, g = state(raw)
    leaves = tuple(j for j, n in enumerate(c) for _ in range(n))
    if m > len(leaves) + 1:
        leaves += (0,) * (m - len(leaves) - 1)
    h = 2 * (len(leaves) + 1 - m)
    align = 4 + 2 * m

    def pad(w):
        return w % 2**align + ((w >> align) << (h + align))

    return visible(t, leaves, k)[2](s, pad(f), pad(g))


def complementary(r, t=0):
    # q=6 and q=9 evaluate to invertible matrices at ordinary blocks.
    s, m, c, x, u, v = r
    for q in (6, 9) if t == 0 else (9,):
        if not (s & q).bit_count() % 2:
            continue
        if q == 6:
            h = ((u & 5) << 1) | ((u & 10) >> 1)
        else:
            h = (u & 15) ^ ((u & 1) << 2)
        a = (h & v).bit_count()
        a += sum(bool(x >> (64 + 4 * i) & 15) for i in range(4) if q >> i & 1)
        # A nonzero centre entry only encodes the trace if the corresponding
        # coefficient of the selected scalar is visible. Check it explicitly.
        n = 4 + 2 * m
        for i, k in enumerate(c):
            if q >> i & 1:
                a += ((u & v) >> n & ((1 << k) - 1)).bit_count()
            n += k
        if a % 2 == 0:
            return False
    return True


def parity(g):
    tests = []
    for c in product(range(2), repeat=4):
        a, b, j, d = c
        p = sum(c)
        for e in range(2):
            z = (
                1 - e,
                e,
                1 + a + b,
                e,
                1 + a + j,
                0,
                a + e,
                1 - e,
                0,
                1 + b + d,
                1 + b - e,
                1 + j + d,
                1 + j - e,
                d + e,
                2 + p,
            )
            y = target(0, c, p + 1, z)
            tests.append(
                [
                    c,
                    e,
                    [
                        i
                        for i, v in enumerate(g["forbidden"])
                        if (y & v).bit_count() % 2
                    ],
                ]
            )
    return tests


def study(t, text):
    raw = [tuple(map(int, line.split())) for line in text.splitlines()]
    rows = [state(r) for r in raw]
    labels = {}
    for r in raw:
        labels.setdefault(r[0], r)
    probes = [
        k
        for k in base.old(58, "horizons")["pivots"][str(t)]["probes"]
        if k % 9 in (3, 4, 5)
    ]
    # A direct check in the original coordinates without compression.
    for r in labels.values():
        for k in probes[:2]:
            assert check(k, t, r), (k, t, r)
    envelope = gate(t, rows, 4, [2] * 4)
    center = {}
    if t == 0:
        for s in labels:
            center[s] = sorted(
                {
                    sum(1 << i for i in range(4) if z // (5**i) % 5 == 3)
                    for w, h, u, v, m, z in raw
                    if s == w
                }
            )
        assert center == {
            s: [{7: 1, 11: 2, 13: 4, 14: 8}.get(s, 0)]
            for s in range(1, 16)
            if s not in (6, 9)
        }
        rows = [r for r in rows if complementary(r)]
        final = gate(t, rows, 4, [2] * 4)
        universal = parity(final)
        assert all(w for c, e, w in universal)
    else:
        rows = [r for r in rows if complementary(r, t)]
        final = gate(t, rows, 4, [2] * 4)
        universal = []
    budgets = {}
    tally = {}
    agents = {}
    for leaves, z in base.allocation(t, 2 if t == 3 else 3):
        counts = tuple(leaves.count(i) for i in range(4))
        m = len(leaves) + 1
        if leaves not in budgets:
            budgets[leaves] = gate(t, rows, m, counts)
            tally[leaves] = [0] * 5
        key = budgets[leaves]
        stat = tally[leaves]
        stat[0] += 1
        G, H = base.slack(t, leaves, z)
        assert G[9] == 0
        if min(G.values()) < 0:
            continue
        stat[1] += 1
        if min(H.values()) < 0:
            continue
        stat[2] += 1
        if any(c and i not in key["labels"] for i, c in enumerate(z, 1)):
            continue
        stat[3] += 1
        a = target(t, counts, m, z)
        if any((v & a).bit_count() % 2 for v in key["forbidden"]):
            continue
        stat[4] += 1
        agents.setdefault(leaves, z)
    return {
        "unrestricted": envelope,
        "slots": sorted(Counter(r[0] for r in raw).items()),
        "examples": labels,
        "reps": [[x, agents.get(x), v, tally[x]] for x, v in budgets.items()],
        "after_scalar": final,
        "parities": universal,
        "center_trace": center,
    }


def run():
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / "slot"
        invoke(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-march=native",
                str(Path(__file__).with_name("horizons_slot.cpp")),
                "-o",
                str(path),
            ],
            check=True,
        )
        return {
            t: study(
                t,
                invoke(
                    [str(path)],
                    input=script(t),
                    text=True,
                    capture_output=True,
                    check=True,
                ).stdout,
            )
            for t in (0, 3)
        }


if __name__ == "__main__":
    emit(run)
