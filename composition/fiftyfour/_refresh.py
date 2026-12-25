"""Exact price intervals for stale tables and independent extensive replay."""

from collections import Counter
from fractions import Fraction as F
from itertools import pairwise
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fortyseven.common import get


def groups(w):
    return sum(bool(w >> (4 + 2 * i) & 3) << i for i in range(4))


def classes(V, unit):
    C = {s: [] for s in range(1, 16)}
    for w, b, m in V:
        g = groups(w)
        assert 2 <= g.bit_count() <= 3
        for bit in (0, 1, 2, 4, 8):
            C[g ^ bit].append([w + 4096 * g, m if unit else 1 << b])
    assert sum(map(len, C.values())) == 1680
    return C


def trace(L, T, root, safe):
    # One physical run for each possible *first* false reply.
    P = Counter()
    for w, m in L:
        j = root
        u = v = 0
        turns = []
        while T[j][0] >= 0:
            x, y, z = T[j]
            if not safe or x < 12:
                turns.append(u + v)
            j = z if w >> x & 1 else y
            u += x < 12
            v += x >= 12
        assert m >> T[j][1] & 1
        P[0, u, v] += 1
        for broken in turns:
            j = root
            u = v = 0
            while T[j][0] >= 0:
                x, y, z = T[j]
                j = z if (w >> x & 1) ^ (u + v == broken) else y
                u += x < 12
                v += x >= 12
            assert m >> T[j][1] & 1
            P[1, u, v] += 1
    assert max(v for _, u, v in P) <= (4 if safe else 12)
    return sorted(P.items())


def solver(path, L, p, safe, bound):
    a, b = p.numerator, p.denominator
    x = f"{len(L)} {a} {b} {int(safe)} 1 {bound}\n" + "".join(
        f"{w} {m}\n" for w, m in L
    )
    M = [
        list(map(int, t.split()))
        for t in check_output([path], input=x, text=True).splitlines()
    ]
    opt, states, calls, n = M[0]
    nodes = M[1:]
    assert len(nodes) == n and all(
        j == -1 or max(x, y) < i for i, (j, x, y) in enumerate(nodes)
    )
    return opt, states, calls, nodes


def curves(safe, unit):
    if safe:
        if unit:
            return [(0, 3, 2), (F(1, 2), 4, 0), (1, 2, 2), (F(3, 2), 5, 0)]
        return [(0, 5, 2), (2, 9, 0), (F(5, 2), 4, 2), (3, 7, 1), (4, 11, 0)]
    if unit:
        return [(0, 3, 2), (1, 5, 0)]
    return [
        (0, 5, 2),
        (F(1, 2), 4, 4),
        (1, 5, 3),
        (F(3, 2), 2, 5),
        (F(5, 3), 7, 2),
        (2, 11, 0),
    ]


def slots(safe, unit):
    high = 5 if unit else 11
    cap = 4 if safe else 12
    T = curves(safe, unit)
    for (l, a, b), (r, i, j) in pairwise(T):
        assert a + b * r == i + j * r
        cuts = {F(l), F(r)}
        for u in range(high + 1):
            for v in range(cap + 1):
                if v != b:
                    p = F(a - u, v - b)
                    if l < p < r:
                        cuts.add(p)
        for q, h in pairwise(sorted(cuts)):
            yield q, h, a, b
    # From here monotonicity and the original raw policies suffice.


def run(inputs, safe, posted=True):
    x = get("hubreads", inputs)
    out = {}
    with TemporaryDirectory() as d:
        path = Path(d) / "ask"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-march=native",
                "-Wall",
                "-Wextra",
                Path(__file__).with_name("refresh.cpp"),
                "-o",
                path,
            ]
        )
        for unit in (True, False):
            C = (
                classes(x["masks"], unit)
                if posted
                else {
                    0: [
                        [w + (groups(w) << 12), m if unit else 1 << b]
                        for w, b, m in x["masks"]
                    ]
                }
            )
            high = 5 if unit else 11
            assert x["unit" if unit else "exact"][1][0][-1][0] == high
            cover = []
            nodes = {}
            memo = {s: [] for s in C}
            experiments = []
            for l, r, a, b in slots(safe, unit):
                p = (l + r) / 2
                target = a + b * p
                upper = []
                for s in C:
                    lower = s == (15 if unit else 7)

                    def isvalid(P, l=l, r=r, a=a, b=b):
                        return all(
                            u + t * v <= a + b * t
                            for (_, u, v), num in P
                            for t in (l, r)
                        )

                    idx = next((k for k, P in memo[s] if isvalid(P)), None)
                    if lower or idx is None:
                        val, count, calls, N = solver(
                            path,
                            C[s],
                            p,
                            safe,
                            high if posted else -int(target * p.denominator),
                        )
                        price = F(val, p.denominator)
                        assert price <= target and (not lower or price == target), (
                            s,
                            p,
                            price,
                            target,
                        )
                        ids = []
                        for j, h, k in N:
                            triple = (j, h, k) if j < 0 else (j, ids[h], ids[k])
                            ids.append(nodes.setdefault(triple, len(nodes)))
                        P = trace(C[s], list(nodes), ids[-1], safe)
                        assert (
                            isvalid(P) and max(u + p * v for (_, u, v), t in P) == price
                        )
                        idx = len(experiments)
                        memo[s].append((idx, P))
                        experiments.append(
                            [s, str(p), str(price), count, calls, ids[-1], P]
                        )
                    upper.append(idx)
                cover.append([str(l), str(r), a, b, upper])
            out["unit" if unit else "exact"] = {
                "segments": cover,
                "nodes": list(nodes),
                "records": experiments,
            }
    return out
