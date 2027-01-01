"""Simultaneous rank-one Walsh returns with both old scalar receipts retained."""

import functools
import operator
from collections import defaultdict
from fractions import Fraction as Q
from itertools import combinations, product
from math import lcm

import numpy as np

from ..sixtytwo.pivotspare import key, past, sign_tables, walsh
from ._write import emit


def matrix(rows):
    D = lcm(*(x.denominator for r in rows for x in r))
    return np.array([[int(D * v) for v in r] for r in rows])


def frame(C, I, w):
    y = np.asarray(C[:, I], dtype=object) @ np.asarray(w, dtype=object)
    return y


def one(C, I, w, S, x):
    # All columns indexed by S added to a scalar solution supported on I.
    J = I + S
    W = [*w, *([Q(0)] * len(S))]
    H = set()
    for a, b in zip(W, x):
        if b:
            H.add(-a / b)
        elif a:
            return
    if len(H) != 2:
        return
    rows = [[a + s * b for a, b in zip(W, x)] for s in sorted(H)]
    assert all(not a * b for a, b in zip(*rows))
    assert all(tuple(frame(C, J, r)) == tuple(frame(C, I, w)) for r in rows)
    return [J, *rows]


def lift(C, I, W, avail, price, base):
    # All one-dimensional freedoms through price two.
    direct = []
    groups = defaultdict(list)
    if not price:
        for i, k in enumerate(I):
            rest = I[:i] + I[i + 1 :]
            M = C[base][:, rest]
            if not round(np.linalg.det(M)):
                continue
            u = np.rint(np.linalg.solve(M, C[base, k])).astype(int)
            assert np.array_equal(C[:, rest] @ u, C[:, k])
            v = one(
                C,
                I,
                W,
                [],
                list(map(Q, map(int, u[:i]))) + [Q(-1)] + list(map(Q, map(int, u[i:]))),
            )
            if v:
                return [v]
        return []
    M = C[base][:, I]
    d = round(np.linalg.det(M))
    assert d
    left = np.rint(d * np.linalg.inv(M)).astype(int)
    X = left @ C[base]
    assert np.array_equal(X[:, I], d * np.eye(len(I), dtype=int))
    outside = d * C - C[:, I] @ X
    for z in avail:
        k = key(outside[:, z])
        if not k:
            direct.append(z)
        else:
            groups[k].append(z)
    result = []
    if price == 1:
        for z in direct:
            v = one(C, I, W, [z], [*[Q(-int(t), d) for t in X[:, z]], Q(1)])
            if v:
                result.append(v)
        return result
    if len(direct) >= 2:
        assert len(I) == 2 and len(direct) == 2
        J = I + direct
        for k in (1, 2, 3):
            parts = ((0, k), sorted(set(range(4)) - {0, k}))
            vectors = []
            for u, v in parts:
                a, b = [Q(int(r), d) for r in X[:, J[u]]]
                c, e = [Q(int(r), d) for r in X[:, J[v]]]
                delta = a * e - b * c
                if not delta:
                    break
                q = [Q(0)] * 4
                q[u] = (e * W[0] - c * W[1]) / delta
                q[v] = (a * W[1] - b * W[0]) / delta
                assert tuple(frame(C, J, q)) == tuple(frame(C, I, W))
                vectors.append(q)
            if len(vectors) == 2:
                result.append([J, *vectors])
    for H in groups.values():
        u = next(i for i, t in enumerate(outside[:, H[0]]) if t)
        for i, j in combinations(H, 2):
            a, b = key([outside[u, j], -outside[u, i]])
            v = one(
                C,
                I,
                W,
                [i, j],
                [*[Q(-int(t), d) for t in X[:, i] * a + X[:, j] * b], Q(a), Q(b)],
            )
            if v:
                result.append(v)
    return result


def pair(H, F, G):
    J, *w = F
    K, *z = G
    return [
        [
            sum(a * b * int(H[i, k]) for i, a in zip(J, x) for k, b in zip(K, y))
            for y in z
        ]
        for x in w
    ]


def response(H, F, G):
    table = pair(H, F, G)
    return len(set(functools.reduce(operator.iadd, table, []))) == 1


def encode(t):
    J, a, b = t
    return [J, list(map(str, a)), list(map(str, b))]


def mixtures():
    table = sign_tables()
    H = walsh(256)

    def marks(s, i, j):
        return [16 * a + b for a, b in product(table[s][i], table[s][j])]

    prev = {(r, s): e for r, s, n, m, d, e in past(62, "pivotspare")["mixed"]}
    ledger = []
    for n, panel in enumerate(past(61, "pivotmixed")["masks"]):
        choices = []
        for side, g, tests, prevtest in panel["tests"]:
            own, other = panel["groups"][side], panel["groups"][1 - side]
            active = {p for i, j, v in own for p in marks(side, i, j)}
            avail = sorted(set(range(256)) - active)
            C = np.array(
                [np.asarray(v) @ H[marks(1 - side, i, j)] for i, j, v in other]
            )
            old = [(i, j) for i, j, v in other]
            base = [old.index(tuple(e[:2] if side else e[2:])) for _, e, _, _ in tests]
            I = marks(side, *g)
            W = [Q(x, 4) for x in next(a for i, j, a in own if [i, j] == g)]
            evidence = prev.get((n, side), {})
            if "partition" in evidence:
                d, R = evidence["partition"]
                col = [
                    I + [k for k, s in R],
                    W + [Q(0)] * len(R),
                    [Q(0)] * 4 + [Q(s, d) for k, s in R],
                ]
                assert tuple(frame(C, I, W)) == tuple(frame(C, col[0], col[2]))
                forms = [col]
            else:
                cost = 0 if not evidence else 1 if "single" in evidence else 2
                forms = lift(C, I, W, avail, cost, base)
                assert forms
            choices.append(forms)
        rows, cols = choices
        wins = [
            [i, j]
            for i, r in enumerate(rows)
            for j, c in enumerate(cols)
            if response(H, r, c)
        ]
        ledger.append([n, list(map(encode, rows)), list(map(encode, cols)), wins])
    return ledger


def boards():
    H = walsh(16)
    records = []
    for n, panel in enumerate(past(60, "batchdistance")["partial"]):
        choices = []
        for side in range(2):
            own, other = [panel[s] for s in ("PQ" if not side else "QP")]
            avail = sorted(set(range(16)) - {k for i, j, *_ in own for k in (i, j)})
            C = matrix(
                [
                    [Q(a) * int(u) + Q(b) * int(v) for u, v in zip(H[i], H[j])]
                    for i, j, a, b in other
                ]
            )
            forms = []
            for i, j, a, b in own:
                I = [i, j]
                if n == 1 and side and i == 0:
                    lifts = []
                    for pairs, _, _ in past(62, "pivotspare")["split"]:
                        ids = [0, 4, 8, 12]
                        rows = []
                        for u, v, p, q in pairs:
                            row = [Q(0)] * 4
                            row[ids.index(u)] = Q(p)
                            row[ids.index(v)] = Q(q)
                            rows.append(row)
                        lifts.append([ids, *rows])
                else:
                    base = next(
                        list(b)
                        for b in combinations(range(3), 2)
                        if round(np.linalg.det(C[list(b)][:, I]))
                    )
                    lifts = lift(C, I, [Q(a), Q(b)], avail, 2, base)
                assert lifts
                forms.append(lifts)
            choices.append(forms)
        R, S = choices
        wins = []
        for a, b in product(range(3), repeat=2):
            good = []
            for i, j in product(range(len(R[a])), range(len(S[b]))):
                t = pair(H, R[a][i], S[b][j])
                if t == [[1, 1], [1, 1]]:
                    good.append([i, j])
            wins.append([a, b, good])
        records.append([[list(map(encode, c)) for c in r] for r in choices] + [wins])
    return records


def run():
    data = {"boards": boards(), "mixed": mixtures()}
    print([[len(c) for r, s, c in row[2]] for row in data["boards"]], flush=True)
    print([(n, len(r), len(c), len(a)) for n, r, c, a in data["mixed"]], flush=True)
    return data


if __name__ == "__main__":
    emit(run)
