"""Eliminate ten-row banks using direction cuts and learned failed punctures."""

from ..thirtythree.variations import old, systems_for_exchange, insert, reduce_row
from ..fortyone.common import get
from itertools import combinations
from functools import cache
from math import lcm, gcd


def run(times, inputs):
    pool, systems, *_ = systems_for_exchange(times)
    data = old("variations")
    R = []
    rational = []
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

        rational.append({i: [v.get(j, 0) for j in K] for i, v in A.items()})
        R.append({i: row(v) for i, v in A.items()})
    cost = {i: sum(max(1, x.bit_length()) for x in pool[i][1]) for i in R[0]}
    ids = sorted(
        (i for i in cost if cost[i] + sum(sorted(cost.values())[:9]) <= 33783),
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
            if len(piv) != len(t):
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

    from .common import get as control

    prior = control("variations")
    assert ids == prior["ids"]
    banned = [sorted(set(prior["chosen"]) - set(prior["failed"]))]
    assert not valid(tuple(banned[0]))
    from pathlib import Path
    from tempfile import TemporaryDirectory
    from subprocess import check_output

    with TemporaryDirectory() as d:
        exe = Path(d) / "price"
        check_output(
            [
                "g++",
                "-O3",
                "-std=c++20",
                "-march=native",
                Path(__file__).with_name("price.cpp"),
                "-o",
                exe,
            ]
        )
        logs = []
        for _ in range(12):
            data = [
                len(ids),
                len(cuts),
                len(banned),
                *[cost[i] for i in ids],
                *cuts,
                *[sum(1 << ids.index(i) for i in B) for B in banned],
            ]
            price, nodes, mask = map(
                int,
                check_output([exe], text=True, input=" ".join(map(str, data))).split(),
            )
            chosen = [i for j, i in enumerate(ids) if mask >> j & 1]
            assert sum(cost[i] for i in chosen) == price
            failed = witness(chosen)
            logs.append([price, nodes, chosen, failed])
            if not failed:
                break
            banned.append(sorted(set(chosen) - set(failed)))
    from collections import Counter

    def dependent(rows):
        piv = {}
        for v in rows:
            v = list(v)
            while any(v):
                j = next(k for k, a in enumerate(v) if a)
                if j not in piv:
                    piv[j] = v
                    break
                u = piv[j]
                v = [x * u[j] - y * v[j] for x, y in zip(v, u)]
                d = gcd(*v)
                if d:
                    v = [x // d for x in v]
            else:
                return True
        return False

    for i in ids:
        v = rational[0][i] + rational[1][i]
        m = lcm(*(x.denominator for x in v))
        q = [int(x * m) for x in v]
        R[0][i] = [x // gcd(*q) for x in q]
        R[1][i] = []
    previous = get("variations")["dependencies"][0]
    learned = [set(t) for t, z in previous]
    counts = Counter()
    common = []
    for n in range(2, 6):
        for t in combinations(ids, n):
            if any(set(g) <= set(t) for g in common):
                continue
            if not any(g <= set(t) for g in learned) and n == 5:
                # The full test is still performed. No cut is inferred.
                counts["unseeded"] += 1
            if dependent([R[0][i] + R[1][i] for i in t]):
                common.append(t)
            counts[str(n)] += 1
    return dict(
        ids=ids,
        cost=[cost[i] for i in ids],
        cuts=cuts,
        ceiling=price,
        logs=logs,
        banned=banned,
        chosen=chosen,
        failed=witness(chosen),
        tested=counts,
        common=common,
    )
