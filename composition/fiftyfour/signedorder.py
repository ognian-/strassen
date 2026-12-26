"""Classify legal schedules preserving all column words of the 21 complete pair returns."""

import json
from collections import Counter
from itertools import groupby
from math import gcd, prod

from ..fortyseven.common import get
from . import _signed as s
from ._legalorders import bits, graph, transition


def inversion_pairs(D):
    # A witnessed inverse of the archived order, and a commuting square.
    rev = set()
    squares = set()
    for x, q in D.items():
        for e in q:
            for t in bits(x >> (e.bit_length())):
                rev.add((e.bit_length() - 1, t.bit_length() - 1 + e.bit_length()))
            for f in q:
                if e < f and e in D[x ^ f] and f in D[x ^ e]:
                    squares.add((e.bit_length() - 1, f.bit_length() - 1))
    assert squares.issubset(rev)
    return rev, squares


def locks(W, T, D):
    rev, sq = inversion_pairs(D)
    pairs = sorted(rev - sq)
    out = []
    k = W[0][0]
    want, _give = s.sides(T[k])
    assert len(pairs) % 4 == 0
    for j in range(0, len(pairs), 4):
        a, b = pairs[j]
        c, d = pairs[j + 3]
        assert a < c < b < d and pairs[j : j + 4] == [
            (x, y) for x in [a, c] for y in [b, d]
        ]
        # Each pair opens a different wanted term and pays it back.
        assert [W[i][1] for i in [a, c, b, d]] == [2, 1, 2, 1]
        assert W[a][4] == W[c][2] and W[b][4] == W[d][2]
        assert {W[a][4], W[b][4]} == set(want)
        assert not {s.column(x) for i in [a, c] for x in W[i][2:]}.intersection(
            s.column(x) for i in [b, d] for x in W[i][2:]
        )
        marks = [1 << i for i in [a, c, b, d]]

        def admits(x, P, D=D):
            for i in P:
                e = 1 << i
                if x & e or e not in D.get(x | e, []):
                    return False
                x |= e
            return True

        first, second, third, fourth = marks
        assert all(
            not (x & first and not x & second and x & third and not x & fourth)
            for x in D
        )
        U = [x for x in D if admits(x, [a, c, b, d]) and admits(x, [b, d, a, c])]
        (x,) = U
        out.append((x, [a, c, b, d]))
    return len(rev), len(sq), out


def weights(D, L, C):
    # Bit j says the second loan opened before the first. Count paths
    # from the labels alone, independently of the square quotient.
    F = {0: Counter({0: 1})}
    signs = {1 << a: (1 << b, 1 << j) for j, (_x, (a, _c, b, _d)) in enumerate(L)}
    for v, U in D.items():
        if not v:
            continue
        counts = Counter()
        for e in U:
            w, m = signs.get(e, (0, 0))
            flag = m if v & w else 0
            for label, n in F[v ^ e].items():
                counts[label | flag] += n
        F[v] = counts
    totals = [F[max(D)][i] for i in range(1 << len(L))]
    assert sorted(totals) == sorted(int(t, 16) for t in C)
    unit = gcd(*totals)
    Z = [x // unit for x in totals]
    for j in range(len(L)):
        e = 1 << j
        assert all(Z[i | e] * Z[0] == Z[i] * Z[e] for i in range(len(Z)) if not i & e)
    return Z


def paths(D, L):
    # Route through all four-step diamonds in order. Other instructions,
    # including those lying between an opening and payment, remain obligatory.
    full = max(D)
    mandatory = {}
    for x, Q in L:
        for i in Q:
            mandatory[x.bit_count()] = x
            x |= 1 << i
        mandatory[x.bit_count()] = x
    pred = {0: None}
    for v, U in D.items():
        if not v or mandatory.get(v.bit_count(), v) != v:
            continue
        for e in sorted(U):
            if v ^ e in pred:
                pred[v] = e
                break
    x = full
    P = []
    while x:
        e = pred[x]
        P.append(e.bit_length() - 1)
        x ^= e
    return P[::-1]


def verify(D, L, P, W, T, slot):
    k, H, debt = slot
    table = {}
    for x, Q in L:
        assert P[x.bit_count() : x.bit_count() + 4] == Q
        table[x.bit_count()] = Q
    for m in range(1 << len(L)):
        u = P[:]
        for j, (x, Q) in enumerate(L):
            assert sum(1 << i for i in u[: x.bit_count()]) == x
            if m >> j & 1:
                u[x.bit_count() : x.bit_count() + 4] = Q[2:] + Q[:2]
        y = 0
        for i in u:
            e = 1 << i
            assert e in D[y | e]
            y |= e
    # In a separate rule, let the original wait for exactly one payment
    # at a forced cut. Check each square in the adjacent transposition path.
    h, d = set(H), Counter(debt)
    want, give = s.sides(T[k])

    def ready(h):
        return set(want) <= h and not set(map(s.column, give)).intersection(
            map(s.column, h)
        )

    out = []
    for j, z in enumerate(P):
        if j in table:
            A, B, C, D0 = table[j]
            saved = prev = None
            result = []
            for order in [
                [A, B, C, D0],
                [A, C, B, D0],
                [C, A, B, D0],
                [C, A, D0, B],
                [C, D0, A, B],
            ]:
                if prev:
                    i, l = [a for a in range(4) if order[a] != prev[a]]
                    assert l == i + 1
                u, v = h, d
                reads = []
                for a, i in enumerate(order):
                    q = W[i][1:]
                    if ready(u):
                        reads.append(a)
                        assert q[0] == 1
                    if q[0] == 2:
                        assert not set(want) <= u
                    u, v = transition(u, v, *q)
                assert reads == ([] if order in ([A, B, C, D0], [C, D0, A, B]) else [2])
                assert len(u) == len(h)
                if prev:
                    assert saved == (u, v)
                saved = u, v
                result.append([order, reads])
                prev = order
            out.append([j, table[j], result])
        h, d = transition(h, d, *W[z][1:])
    return out


def examine(X, p):
    H = s.history(*p, X)
    groups = []
    reverse = []
    for k, jobs in groupby(range(len(X)), lambda i: X[i][0]):
        J = list(jobs)
        W = [X[j] for j in J]
        slot = H["slots"][J[0]]
        v, D = graph(W, slot, p[2], not J[0])
        a, b, L = locks(W, p[2], D)
        assert int(v["sinks"], 16) == len(v["classes"]) == 1 << len(L)
        v["pairs"] = [a, b]
        v["start"] = J[0]
        if L:
            v["weights"] = weights(D, L, v["classes"])
            P = paths(D, L)
            v["flips"] = verify(D, L, P, W, p[2], slot)
            v["common"] = P
        groups.append(v)
        reverse.extend(W[j] for j in v["furthest"])
    assert not s.ledger(reverse) and s.history(*p, reverse)["terminal"] == H["terminal"]
    return {
        "groups": groups,
        "component": hex(prod(int(t["classes"][t["index"]], 16) for t in groups)),
        "total": hex(prod(int(t["allowed"], 16) for t in groups)),
        "count": prod(len(t["classes"]) for t in groups),
        "nominal": [25 + sum(3 - 2 * n for n, *_ in p[2][:i]) for i in range(17)],
    }


def run(times, inputs):
    S = get("stock", inputs)
    C = json.loads(s.FILE.read_text())
    X = s.source()
    results = {}
    for key, L in C["circuits"].items():
        W = s.insert(X[int(key)], L, C["pairs"])[0]
        p = s.from_inputs(S["inputs"], int(key))
        results[key] = examine(W, p)
    G = [g for q in results.values() for g in q["groups"]]
    assert all(max(x["nominal"]) == 31 for x in results.values())
    assert sum(x["length"] for x in G) == S["auxiliary"]
    return {
        "totals": {
            key: sum(g[key] for g in G)
            for key in [
                "length",
                "ideals",
                "reachable",
                "accepted",
                "arcs",
                "squares",
                "distance",
            ]
        },
        "changed": sum(g["all"] != g["allowed"] for g in G),
        "words": results,
    }
