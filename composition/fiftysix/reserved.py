"""Successive corrections and two changing reference tariffs."""

from fractions import Fraction as Q
from functools import cache
from itertools import combinations, pairwise, product

from ..fiftyfive.releasebill import bill, valid
from ..fiftyfour.flags import moves

KINDS = "joint", "drain", "busy", "first"
MODES = "once", "arm", "job"


@cache
def trips(S, kind, cap, back):
    groups = {q: [] for q in valid(S)}
    for q, r in product(valid(S), valid((3 - sum(S),))):
        A = moves(q, r)
        if len(A) > cap:
            continue
        if kind == "joint":
            ends = [(q,)]
        elif kind == "first":
            ends = [
                (q, tuple(r[k] if k == i else q[k] for k in range(3)))
                for i in sorted(A)
            ]
        else:
            ends = [(q, r)]
        for t in ends:
            for z in valid(S):
                B = moves(t[-1], z)
                if len(B) > back or kind in ("busy", "first") and B & moves(q, t[-1]):
                    continue
                groups[q].append((r, t[-1], z))
    return groups


def weak(X, Y):
    return all(x <= y for x, y in zip(X, Y, strict=True))


@cache
def prune(*rows):
    return tuple(
        sorted({r for r in rows if not any(r != s and weak(r, s) for s in rows)})
    )


def dominates(X, Y):
    return all(any(weak(x, y) for y in Y) for x in X)


@cache
def row(req, seq, h, g, mode):
    n = sum(len(moves(a, b)) for a, b in pairwise(seq))
    v = bill(req, seq, n, g, mode)
    return (*v, h)


def plans(req, S, kind, mode, a, b):
    T = trips(S, kind, a, b)
    C = {}
    for q, V in T.items():
        r1 = row(req, (q,), 1, 0, mode)
        for r, t, z in V:
            r2 = row(req, (q, r), 1, 1, mode)
            r3 = row(req, (q, t, z), 2, 1, mode)
            for s, u, v in T[z]:
                r4 = row(req, (q, t, z, s), 2, 2, mode)
                r5 = row(req, (q, t, z, u, v), 2, 2, mode)
                U = prune(r1, r2, r3, r4, r5)
                if U not in C:
                    C[U] = (q, r, t, z, s, u, v)
    K = {}
    for V in sorted(C, key=lambda p: (len(p), p)):
        if not any(dominates(U, V) for U in K):
            K = {u: r for u, r in K.items() if not dominates(V, u)}
            K[V] = C[V]
    return K


def unit_traces(req, S):
    K = plans(req, S, "drain", "job", 1, 1)
    f = Q(7, 4)
    examples = []
    for p in (0, Q(1, 8), Q(1, 6), Q(1, 4), Q(1, 3), Q(3, 8), Q(7, 8), 1, Q(9, 8)):
        amount = 5 + f
        charges = [
            amount + p,
            amount + min(3 * p, p + Q(1, 4)),
            amount + max(p, min(4 * max(0, p - Q(1, 8)), Q(7, 8))),
        ]
        T = {t: max(x + y * p + z * f for x, y, z, *_ in t) for t in K}
        best = min(T.values())
        assert best == min(3 + 3 * p + 2 * f, 6 + f)
        assert (best < charges[0]) == (p < Q(1, 8) or p > 1)
        assert (best < charges[1]) == (p < Q(1, 4) or p > Q(3, 4))
        assert (best < charges[2]) == (p < Q(1, 8) or Q(1, 4) < p < Q(3, 8) or p > 1)
        assert (min(best, charges[0]) < charges[2]) == (
            p < Q(1, 8) or Q(1, 6) < p < Q(7, 8) or p > 1
        )
        examples.append(
            [
                str(p),
                str(best),
                [str(a) for a in charges],
                [i for i, t in enumerate(K) if T[t] == best],
            ]
        )
    return [req, S, list(K.items()), examples]


def threshold(req, S, kind, mode):
    K = plans(req, S, kind, mode, 1, 1)
    return [req, S, kind, mode, list(K.items())]


def reverse(S, kind, a, b):
    # At zero p and fees a winning two-arm plan stays entirely on 2 and 4 or 3 and 4.
    T = trips(S, kind, a, b)
    for allowed in ({2, 4}, {3, 4}):
        rows = {q: [r for r in X if set(q).union(*r) <= allowed] for q, X in T.items()}
        for q, H in rows.items():
            for r, t, z in H:
                if rows[z]:
                    return (q, r, t, z, *rows[z][0])
    return None


def run(times, inputs):
    marked = []
    for S, a, b in product(combinations(range(3), 2), range(1, 4), range(1, 4)):
        w = [reverse(S, kind, a, b) for kind in KINDS]
        assert list(map(bool, w)) == [True, True, a + b >= 3, b >= 2]
        marked.append([S, a, b, w])
    cases = [
        threshold(*p) for p in product((2, 3), combinations(range(3), 2), KINDS, MODES)
    ]
    return {
        "branches": cases,
        "reverse": marked,
        "slices": [unit_traces(2, (0, 1)), unit_traces(3, (1, 2))],
    }
