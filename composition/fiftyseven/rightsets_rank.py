"""Dependent-slice screen and a live-output test at a two-slot boundary."""

from collections import Counter
from functools import cache
from itertools import combinations

from ..fiftysix import sevenlabels as old
from .rightsets import read


def spaces():
    seen = set()
    for _, _, t, _ in old.T:
        X = [u for u, _, _ in t]
        M = [old.src.outer(y, z) for _, y, z in t]
        for I in combinations(range(13), 8):
            r = len(old.span(X[i] for i in I))
            if r > 5:
                continue
            B = tuple(sorted(M[i] for i in range(13) if i not in I))
            b = old.span(B)
            key = tuple(
                old.normal({i: v for i, v in b.items() if i != j}, u)
                for j, u in sorted(b.items())
            )
            if key not in seen:
                seen.add(key)
                yield r, B


@cache
def masks(k):
    V = range(1 << k)
    adj = [sum(1 << s for s in V if not s & u & ~(s << 1)) for u in V]
    hit = [sum(1 << s for s in V if s & u == u) for u in V]
    dist = []
    for u in V:
        F = [0] * (k + 1)
        for s in V:
            F[(u ^ s).bit_count()] |= 1 << s
        for j in range(k):
            F[k - j - 1] |= F[k - j]
        dist.append(F)
    return adj, hit, dist


def labels(B, k):
    _, n, *tail = old.case(old.cost(B), k)
    need = [0, *tail[: n - 1]]
    decode = tail[n - 1 :]
    adj, hit, dist = masks(k)
    layer = {
        1 << i: sorted(range(1 << i), key=lambda j: -need[(1 << i) + j])
        for i in range(n.bit_length() - 1)
    }

    def rec(V, tie, lost):
        d = len(V)
        if d == n:
            yield tuple(
                sorted(
                    decode[sum(t for t in layer if (V[t] >> j) & 1)] for j in range(k)
                )
            )
            return
        S = adj[tie]
        if 2 * d == n:
            S &= hit[lost]
        for j in layer[d]:
            S &= dist[V[j]][need[d + j]]
            if not S:
                return
        while S:
            bit = S & -S
            S -= bit
            x = bit.bit_length() - 1
            yield from rec(V + [u ^ x for u in V], tie & ~(x ^ (x << 1)), lost & ~x)

    yield from rec([0], (1 << k) - 2, (1 << k) - 1)


def dependent():
    tally = Counter()
    survivors = []
    for i, (r, B) in enumerate(spaces()):
        for k in range(r + 4, 10):
            L = list(labels(B, k))
            tally[r, k, "all"] += 1
            tally[r, k, "any"] += bool(L)
            tally[r, k, "words"] += len(L)
            if L:
                stats = Counter()
                H = list(old.branch(B, L, stats))
                if H:
                    survivors.append([i, B, len(H)])
                tally[r, k, "joint"] += len(H)
    return [[*v, w] for v, w in sorted(tally.items())], survivors


ORDER = [
    ("x", 0, 1, 8),
    ("y", 1, 2, 4),
    ("p", 0, 0, 32),
    ("y", 0, 2, 16),
    ("y", 1, 18, 128),
    ("p", 1, 1, 48),
    ("y", 0, 18, 8),
    ("p", 0, 7, 128),
    ("x", 0, 8, 64),
    ("p", 0, 6, 8),
    ("x", 0, 2, 128),
    ("p", 1, 8, 1),
    ("x", 0, 130, 64),
    ("x", 0, 194, 1),
    ("p", 0, 9, 6),
    ("x", 0, 4, 256),
    ("y", 1, 64, 256),
    ("p", 0, 11, 1),
    ("x", 0, 4, 32),
    ("y", 1, 16, 32),
    ("y", 1, 48, 128),
    ("y", 1, 176, 256),
    ("p", 1, 2, 32),
    ("x", 0, 36, 16),
    ("y", 1, 16, 32),
    ("y", 1, 48, 128),
    ("p", 1, 4, 34),
    ("x", 0, 52, 2),
    ("y", 1, 16, 32),
    ("p", 0, 5, 2),
    ("x", 0, 32, 256),
    ("y", 1, 8, 64),
    ("p", 1, 12, 8),
    ("x", 0, 288, 16),
    ("y", 1, 8, 128),
    ("p", 1, 13, 0),
    ("x", 0, 304, 128),
    ("p", 0, 14, 8),
    ("s", 1, 0, 0),
    ("x", 0, 16, 32),
    ("p", 0, 3, 18),
    ("s", 1, 0, 128),
    ("y", 0, 1, 64),
    ("y", 0, 65, 128),
    ("p", 0, 10, 0),
    ("s", 1, 0, 73),
]


def replay():
    lists = read("sevenlabels")["packed"]
    x = read("sevenprice")
    W = [
        [(k % 512, k // 512 % 512, k // 512**2) for k in row]
        for d, *row in lists
        if d == 7
    ][26]
    assert len(lists) == 322 and x["scores"][26][2] == 34
    assert min(row[-1] for row in x["cost"]) == 44
    regs = [None, None]
    used = []
    outputs = [0] * 8
    add = Counter()
    for side, k, u, v in ORDER:

        def present(s, n):
            return n.bit_count() == 1 or (s, n) in regs

        add[side] += 1
        if side in ("x", "y"):
            assert present(side, u) and present(side, v)
            regs[k] = side, u ^ v
            continue
        if side == "p":
            assert present("x", W[u][0]) and present("y", W[u][1])
            used.append(u)
            mask = 1 << u
        else:
            assert side == "s" and all(q[0] == "p" for q in regs)
            mask = regs[0][1] ^ regs[1][1]
        regs[k] = "p", mask
        add["push"] += v.bit_count()
        for i in range(8):
            if v >> i & 1:
                outputs[i] ^= mask
    assert sorted(used) == list(range(15))
    assert outputs == [
        sum(((z >> i) & 1) << j for j, (_, _, z) in enumerate(W)) for i in range(8)
    ]
    assert sum(add.values()) - 15 - 8 == 44
    return {"order": ORDER, "counts": dict(add), "outputs": outputs}


def live(row):
    @cache
    def F(i, r):
        a = row[i]
        if i + 1 == len(row):
            return min(r.bit_count() + a.bit_count(), 1 + (r | a).bit_count())
        best = 999
        for d in range(256):
            cost = F(i + 1, d)
            for z in [1, 2, 3]:
                x = r ^ (d if z & 1 else 0)
                y = a ^ (d if z & 2 else 0)
                best = min(best, cost + 1 + (x | y).bit_count())
                if z != 3:
                    best = min(best, cost + x.bit_count() + y.bit_count())
        return best

    return F(1, row[0])


def run():
    result = replay()
    result["live"] = [
        live(a)
        for a in (
            [201, 193, 219],
            [201, 219, 193],
            [201, 193, 219, 73],
            [201, 193, 73, 219],
        )
    ]
    result["dependent"] = dependent()
    return result
