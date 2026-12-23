"""Eliminate ten-row banks using direction cuts and learned failed punctures."""

from functools import cache
from itertools import combinations
from math import gcd, lcm

from ..thirtythree.variations import insert, old, reduce_row, systems_for_exchange


def run(
    times,
    inputs,
    expand=True,
    level=1,
    audit=None,
    *,
    first_rows=None,
    systems_audit=None,
):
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
    if expand:
        ceiling = sorted(
            set(
                v + sum(sorted(cost.values())[:9])
                for v in cost.values()
                if v + sum(sorted(cost.values())[:9]) > 33783
            )
        )[level]
    else:
        ceiling = 33783
    ids = sorted(
        (i for i in cost if cost[i] + sum(sorted(cost.values())[:9]) <= ceiling),
        key=lambda i: (cost[i], i),
    )
    if systems_audit:
        return systems_audit(ids, cost, R)
    if first_rows is not None:
        ids = ids[:first_rows]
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

    if audit:
        return audit(ids, cuts, cost, valid, witness)

    from ..fortythree.common import get as control

    prior = control("variations")
    assert ids[: len(prior["ids"])] == prior["ids"]
    banned = [sorted(set(prior["chosen"]) - set(prior["failed"]))]
    assert not valid(tuple(banned[0]))
    banned = list(map(list, prior["banned"]))
    circuits = []
    for n in range(2, 5):
        for g in combinations(ids, n):
            if not any(set(q) <= set(g) for q in circuits) and not valid(g):
                circuits.append(g)
    initial = len(circuits)
    if expand:
        from ..fortythree.common import get as previous

        banned = previous("variations")["banned"]
        circuits = []

    def shrink(g):
        g = list(g)
        for i in g[:]:
            if not valid(tuple(j for j in g if j != i)):
                g.remove(i)
        return tuple(sorted(g))

    shrunk = [shrink(g) for g in banned]
    banned = sorted(set(map(tuple, circuits + shrunk)))
    from pathlib import Path
    from subprocess import check_output
    from tempfile import TemporaryDirectory

    from .common import get

    base = get("variations")
    with TemporaryDirectory() as d:
        exe = Path(d) / "price"
        check_output(
            [
                "g++",
                "-O3",
                "-std=c++20",
                "-march=native",
                Path(__file__).parents[1]
                / ("fortysix/price.cpp" if level > 1 else "fortytwo/price.cpp"),
                "-o",
                exe,
            ]
        )
        tests = []
        old_n = len(base["ids"])
        assert ids[:old_n] == base["ids"]

        def test(sub):
            data = [
                old_n,
                len(cuts),
                len(sub),
                *[cost[i] for i in ids[:old_n]],
                *[c & ((1 << old_n) - 1) for c in cuts],
                *[sum(1 << ids.index(i) for i in g) for g in sub],
            ]
            price, nodes, mask = map(
                int,
                check_output([exe], text=True, input=" ".join(map(str, data))).split(),
            )
            return [sub, price, nodes, [i for j, i in enumerate(ids) if mask >> j & 1]]

        banned = base["banned"][:]
        for g in list(banned):
            sub = [x for x in banned if x != g]
            tests.append(test(sub))
            if tests[-1][1] == -1:
                banned = sub
        banned = list(map(tuple, banned))
        logs = []
        for _ in range(40):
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
            if price == -1:
                logs.append([price, nodes, [], None])
                break
            assert sum(cost[i] for i in chosen) == price
            failed = witness(chosen)
            logs.append([price, nodes, chosen, failed])
            if not failed:
                break
            g = shrink(sorted(set(chosen) - set(failed)))
            assert g not in banned
            banned.append(g)
            if price < prior["ceiling"]:
                break
    return dict(
        tests=tests,
        ids=ids,
        circuits=initial,
        shrunk=shrunk,
        banned=banned,
        logs=logs,
        ceiling=price,
    )
