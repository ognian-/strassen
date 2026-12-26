"""Exact price of buying arbitrary reevaluations with a register charged per delayed write."""

from itertools import combinations
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fortyseven.common import get
from ._cubics import Table, adj
from ._serialports import Physical, charged, tariffs, words


def binary(exe, L, ks):
    values = [len(L)] + [x for row in L for x in row] + list(ks)
    data = check_output([str(exe)], input=" ".join(map(str, values)), text=True)
    return [list(map(int, x.split())) for x in data.splitlines()]


def read(E, k, cost, tail):
    path = [
        (u, 1 + (p & 1), p >> 1) for u, p in zip(tail[::4], tail[1::4], strict=True)
    ]
    gaps = words(E, path)
    keep = tail[2::4]
    assert len(keep) == len(path) and max(t.bit_count() for t in keep) <= k
    # Retain the largest component of each right vertex in the chain
    # of contacts joined by an unbroken run of kept cuts.
    paid = []
    for r in range(len(path)):
        P = [(i, E.index(e)) for i, g in enumerate(gaps) for e in g if e[1] == r]
        assert len(P) == 3
        groups = []
        last = -1
        for i, j in P:
            if last < 0 or any(not t >> r & 1 for t in keep[last:i]):
                groups.append([])
            groups[-1].append(j)
            last = i
        groups.sort(key=len, reverse=True)
        for group in groups[1:]:
            paid.extend(group)
    assert len(paid) == cost == sum(tail[3::4])
    return path, sorted(paid)


def frontier(E, ks, orders, exe):
    L, R = adj(E)
    G = Table(L, R)
    desk = Physical(E, orders)
    trials = binary(exe, L, ks)
    routes = []
    for k, b, _nodes, _size, ok, *tail in trials:
        if not ok:
            continue
        path, paid = read(E, k, b, tail)
        cap = 18 + k
        S = charged(E, paid, path, desk, cap)
        # Recheck the optimum for this disclosed set by the simpler subset test.
        F = tariffs(G, {x: int(i not in paid) for i, x in enumerate(E)})
        A, B, tests = F.optimum()
        assert A[0] == B[0] == cap
        S["fixed"] = tests
        routes.append(S)
    assert len(routes) == len(ks)
    return {"edges": E, "trials": trials, "routes": routes}


def independent(E, k):
    # Enumerate the least price directly by subsets. Used on the small torus.
    G = Table(*adj(E))
    for j in range(len(E) + 1):
        choices = []
        for S in combinations(range(len(E)), j):
            W = tariffs(G, {x: int(i not in S) for i, x in enumerate(E)})
            if W.decide(k + 18, False)[1]:
                choices.append(sum(1 << i for i in S))
        if choices:
            return choices
    raise AssertionError


def run(times, inputs):
    T = get("cubics", inputs)["torus"]
    O = get("rightgaps", inputs)["orders"]
    out = []
    with TemporaryDirectory() as d:
        exe = Path(d) / "gaps"
        check_output(
            [
                "g++",
                "-O3",
                "-std=c++17",
                str(Path(__file__).with_suffix(".cpp")),
                "-o",
                str(exe),
            ]
        )
        for Q, h in zip(T, [3, 5], strict=True):
            E = [tuple(e) for e in Q["edges"]]
            D = frontier(E, range(h + 1), O, exe)
            if h == 3:
                sets = [independent(E, k) for k in range(h + 1)]
                for S, X in zip(sets, D["routes"], strict=True):
                    assert sum(1 << i for i in X["paid"]) in S
                D["small"] = sets
            out.append(D)
    return {"graphs": out}
