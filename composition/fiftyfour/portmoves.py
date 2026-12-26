"""Reconfiguration of purchase sets and physical serial reorderings."""

from collections import Counter
from itertools import combinations, product
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftythree.barriers import loads
from ..fortyseven.common import get
from ._cubics import Table, adj, recipe
from ._serialports import Physical, charged, orientation, tariffs
from ._vertex import local
from .rightgaps import witness


def joins(V, dist):
    U = set(V)
    out = []
    while U:
        t = min(U)
        Q = [t]
        U.remove(t)
        for v in Q:
            A = {w for w in U if (w ^ v).bit_count() == dist}
            Q.extend(sorted(A))
            U -= A
        out.append(Q)
    return out


def subsets(E, V):
    # k=1. For paid budgets larger than two enumerate every superset and
    # every candidate not containing any previously known feasible subset.
    F = Table(*adj(E))
    optimum = V[1]
    direct = [joins(U, 2) for U in V]
    U = set(optimum)
    counts = []
    for b in range(2, 5):
        if b > 2:
            for P in combinations(range(len(E)), b):
                W = tariffs(F, {e: int(i not in P) for i, e in enumerate(E)})
                if W.decide(19, False)[1]:
                    U.add(sum(1 << j for j in P))
        out = [sorted(set(S) & set(optimum)) for S in joins(U, 1)]
        counts.append([b, len(U), [x for x in out if x]])
    return {
        "changes": direct,
        "toggles": counts,
        "extensions": [[p, [q for q in V[0] if not p & ~q]] for p in optimum],
    }


def choose(E, required):
    L, R = adj(E)
    options = []
    for r, Y in enumerate(R):
        S = [p for p in Y if E.index((p, r)) not in required]
        options.append((r, list(combinations(S, 2))))
    options.sort(key=lambda t: len(t[1]))

    def rec(i, D, M):
        if i == len(options):
            return D, M
        r, C = options[i]
        for u, v in C:
            n = [t.copy() for t in D]
            n[u][v] = D[u].get(v, []) + [r]
            n[v][u] = n[u][v]
            if len(n[u]) > 2 or len(n[v]) > 2 or len(n[u][v]) > 2:
                continue
            if len(n[u][v]) == 2 and (L[u][0] not in n[u][v] or L[v][0] not in n[v][u]):
                continue
            path = [u, v]
            while len(n[path[-1]]) == 2 and len(path) <= len(L):
                path.append(next(iter(set(n[path[-1]]) - {path[-2]})))
            if len(path) > len(L):
                continue
            ans = rec(
                i + 1,
                n,
                M + [j for j, (k, w) in enumerate(E) if w == r and k not in [u, v]],
            )
            if ans:
                return ans
        return None

    U = rec(0, [{} for t in L], [])
    if U is None:
        return None
    D, paid = U
    order = []
    while len(order) < len(L):
        u = min(i for i, row in enumerate(D) if len(row) <= 1 and i not in order)
        while True:
            order.append(u)
            T = set(D[u]) - set(order)
            if not T:
                break
            (u,) = T
    path = []
    for j, u in enumerate(order):
        a, b = set(), set()
        if j:
            a.update(D[u].get(order[j - 1], []))
        if j + 1 < len(order):
            b.update(D[u].get(order[j + 1], []))
        for t, early in product([1, 2], range(2)):
            X = {L[u][t]} | ({L[u][0]} if early else set())
            if X >= a and not b & X:
                path.append((u, t, early))
                break
        else:
            raise AssertionError
    return path, sorted(paid)


def whole():
    B, M = local(1, 3)
    with TemporaryDirectory() as d:
        exe = Path(d) / "right"
        check_output(
            [
                "g++",
                "-O3",
                "-std=c++17",
                str(Path(__file__).with_name("rightgaps.cpp")),
                "-o",
                str(exe),
            ]
        )
        result = check_output(
            [str(exe), "whole"], input=" ".join(map(str, B + M)), text=True
        )
    U = [list(map(int, t.split())) for t in result.splitlines()]
    L = B + M
    path = witness(L, [], 0, U[-1][3:])
    assert max(loads([L[j] for j in path])) == 16
    return U, path


def moves(P, Q):
    # Label repeated products in order of occurrence so that distinct calls
    # remain distinct. Preserve a deterministic tie order in both scripts.
    W = list(P)
    assert Counter(P) == Counter(Q)
    out = []
    for i, t in enumerate(Q):
        j = W.index(t, i)
        if i != j:
            W.insert(i, W.pop(j))
            out.append((j, i, max(loads([t for t, _ in W]))))
    assert W == list(Q)
    return len(out), max((t[2] for t in out), default=0)


def cross(A, B):
    # Make the coordinates disjoint. Commute every position by adjacent moves.
    U = [x << 36 for x in A]
    W = U + list(B)
    h = max(loads(W))
    steps = 0
    for i in range(len(B)):
        for j in range(len(A) + i, i, -1):
            W[j], W[j - 1] = W[j - 1], W[j]
            h = max(h, max(loads(W)))
            steps += 1
    assert W == list(B) + U
    return [h, steps]


def run(times, inputs):
    S = get("gapprices", inputs)["graphs"]
    orders = get("rightgaps", inputs)["orders"]
    B, M = local(1, 3)
    right = tuple(B[j] for j in orders[0][1]) + M
    left = [recipe(orientation(a, b)) for a, b in product([1, 2], [0, 1])]
    Q = [left[0], right]
    # Each marked right endpoint duplicates a local mask. Preserve roles.
    tags = tuple((t, int(j >= len(B))) for j, t in enumerate(right))
    assert not set(local(0, 3)[0]) & set(local(0, 3)[1])
    labeled = [tuple((t, 0) for t in s) for s in left]
    results = []
    for X in S:
        E = list(map(tuple, X["edges"]))
        steps = [z["paid"] for z in X["routes"][1:]]
        path, paid = choose(E, steps[0])
        z = charged(E, paid, path, Physical(E, orders), 18)
        previous = paid
        for P in steps:
            assert set(P) < set(previous)
            previous = P
        results.append({"initial": z, "rest": steps})
    E = list(map(tuple, S[0]["edges"]))
    assert all(choose(E, x["paid"]) for x in S[0]["routes"][1:])
    return {
        "subsets": subsets(E, S[0]["small"]),
        "nested": results,
        "whole": whole(),
        "internal": [
            [moves(P, Q) for P, Q in product(group, repeat=2)]
            for group in [labeled, [tags, tags[::-1]]]
        ],
        "cross": [cross(Q[i], Q[j]) for i, j in [(0, 0), (0, 1), (1, 1)]],
    }
