"""Price layers and exchanges. A nonzero dual direction must see three rows."""

from ..thirtythree.variations import old, systems_for_exchange, insert, reduce_row
from .common import get
from itertools import combinations
from functools import cache
from pathlib import Path
from tempfile import TemporaryDirectory
from subprocess import check_output
from math import lcm, gcd


def run(times, inputs):
    pool, systems, *_ = systems_for_exchange(times)
    data = old("variations")
    R = []
    for sys in systems:
        t = {}
        for i in data["prefix"]:
            assert insert(t, sys[i])
        A = {i: reduce_row(t, sys[i]) for i in data["live"]}
        K = sorted(set().union(*A.values()))

        def row(v):
            m = lcm(*(x.denominator for x in v.values()))
            q = [int(m * v.get(j, 0)) for j in K]
            d = gcd(*q)
            return [x // d for x in q]

        R.append({i: row(v) for i, v in A.items()})
    cost = {i: sum(max(1, x.bit_length()) for x in pool[i][1]) for i in R[0]}
    ids = sorted(
        (i for i in cost if cost[i] + sum(sorted(cost.values())[:9]) <= 33695),
        key=lambda i: (cost[i], i),
    )
    assert len(ids) <= 64

    def support(T, a, b, z, w):
        return sum(1 << j for j, i in enumerate(ids) if z * T[i][a] + w * T[i][b])

    cuts = [support(R[0], j, j, 1, 0) for j in range(8)]
    extra = set()
    for T in R:
        for i, j in combinations(range(8), 2):
            for t in ids:
                u, v = T[t][i], T[t][j]
                if u or v:
                    extra.add(support(T, i, j, v, -u))
    cuts += sorted(extra - set(cuts), key=lambda q: (q.bit_count(), q))
    assert all(cuts)

    @cache
    def valid(t):
        for T in R:
            piv = {}
            for i in t:
                row = T[i]
                while any(row):
                    a = next(j for j, x in enumerate(row) if x)
                    if a not in piv:
                        piv[a] = row
                        break
                    b = piv[a]
                    row = [u * b[a] - v * row[a] for u, v in zip(row, b)]
                    if any(row):
                        h = gcd(*row)
                        row = [x // h for x in row]
            if len(piv) != 8:
                return False
        return True

    def witness(t):
        return next(
            (
                s
                for s in combinations(t, 2)
                if not valid(tuple(sorted(set(t) - set(s))))
            ),
            None,
        )

    feed = " ".join(
        map(str, [len(ids), len(cuts), 33679, 33695, *[cost[i] for i in ids], *cuts])
    )
    front = {}
    with TemporaryDirectory() as d:
        exe = Path(d) / "price"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-mpopcnt",
                Path(__file__).with_name("banks.cpp"),
                "-o",
                exe,
            ]
        )
        for line in check_output([exe], input=feed, text=True).splitlines():
            flag, *vals = line.split()
            p, x, y, *v = map(int, vals)
            h = front.setdefault(p, dict(winners=[], rejected=0))
            if flag == "z":
                h["counts"] = [x, y, *v]
                assert h["rejected"] + len(h["winners"]) == v[0]
                continue
            t = [a for j, a in enumerate(ids) if x >> j & 1]
            assert len(t) == 10 and sum(map(cost.get, t)) == p
            if flag == "c":
                assert (x & cuts[y]).bit_count() < 3
                h["direction"] = [t, y]
            elif bad := witness(t):
                h.setdefault("failed", [t, bad])
                h["rejected"] += 1
            else:
                h["winners"].append(t)
    oldtable = get("variations")
    assert front[33679]["counts"][:2] == oldtable["front"][-1][1:3]
    starts = set()
    for base, r in oldtable["ext"]:
        starts.update(tuple(sorted(t)) for p, t in r[-2] if p == 36995)
        for p, a, b, i, j in r[-1][1]:
            starts.add(tuple(sorted((set(base + r[2:4]) - {a, b}) | {i, j})))
    results = []
    for base in sorted(starts):
        assert not witness(base)
        hist = [0, 0, 0]
        gains = []
        out = sorted(set(cost) - set(base), key=lambda i: (cost[i], i))
        for gone in combinations(base, 3):
            keep = tuple(sorted(set(base) - set(gone)))
            hist[0] += 1
            bound = sum(map(cost.get, gone))
            for ix, i in enumerate(out):
                if 3 * cost[i] > bound:
                    break
                for jx, j in enumerate(out[ix + 1 :], ix + 1):
                    if cost[i] + 2 * cost[j] > bound:
                        break
                    for k in out[jx + 1 :]:
                        fee = cost[i] + cost[j] + cost[k]
                        if fee > bound:
                            break
                        hist[1] += 1
                        if witness(keep + (i, j, k)):
                            continue
                        hist[2] += 1
                        gains.append([36995 - bound + fee, gone, [i, j, k]])
        results.append([base, hist, sorted(gains)])
    return dict(
        ids=ids,
        cuts=cuts,
        front=sorted(front.items()),
        exchanges=results,
        checks=valid.cache_info().currsize,
    )
