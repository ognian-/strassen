"""Changing eligibility when the reservation for a shared arm can be released."""

from collections import Counter
from fractions import Fraction as Q
from functools import cache
from itertools import combinations, pairwise, product

from z3 import And, Not, Or, Reals, SolverFor, sat, unsat

from composition.fiftyfour.flags import legal, loss, moves, row

from ..fiftyfour.common import past


@cache
def valid(names):
    return [
        q for q in product((2, 3, 4), repeat=3) if len(set(q)) == 2 and legal(q, names)
    ]


def bill(req, seq, n, g, mode):
    a, b, c, d, e = row(req, seq, n, g)
    if mode == "once":
        return a, b, c, d, e
    starts = [k for q, r in pairwise(seq) for i, k in enumerate(r) if k != q[i]]
    pickups = [k for q, r in pairwise(seq) for k in set(r) - set(q)]
    b = int(4 in seq[0]) + (starts if mode.endswith("job") else pickups).count(4)
    return a, b, c, d, e


def policies(req, S, kind, cap, back, mode, cap2):
    k = 3 - sum(S)
    choices = {}
    for q, r in product(valid(S), valid((k,))):
        A = moves(q, r)
        if len(A) > cap:
            continue
        a = bill(req, [q], 0, 0, mode)
        b = bill(req, [q, r], len(A), 1, mode)
        if kind == "joint":
            starts = [([q], set(), q)]
        elif kind in ("busy", "drain"):
            starts = [([q, r], A, r)]
        else:
            starts = []
            for i in sorted(A):
                t = tuple(y if h == i else x for h, (x, y) in enumerate(zip(q, r)))
                starts.append(([q, t], {i}, t))
        for seq, B, t in starts:
            for z in valid(S if back is None else back):
                L = moves(t, z)
                if len(L) > cap2 or kind in ("busy", "first") and B & L:
                    continue
                choices.setdefault(
                    (a, b, bill(req, seq + [z], len(B) + len(L), 1, mode)), (q, r, t, z)
                )
    return choices


def dominates(U, V):
    return all(any(all(x <= y for x, y in zip(r, s)) for s in V) for r in U)


def frontier(P):
    K = []
    for candidate in sorted(P):
        if not any(dominates(r, candidate) for r in K):
            K = [r for r in K if not dominates(candidate, r)] + [candidate]
    return tuple(K)


def exists(*atoms):
    s = SolverFor("QF_LRA")
    s.add(*atoms)
    t = s.check()
    assert t in (sat, unsat)
    return t == sat


def cheaper(K, p, f, w, h, g, bar):
    return Or(*(And(*(loss(r, p, f, w, h, g) < bar for r in rows)) for rows in K))


@cache
def split(K):
    if not any(r[1] > 1 for rows in K for r in rows):
        return False
    p, f, w, h, g, q = Reals("p f w h g q")

    def win(a):
        return cheaper(K, a, f, w, h, g, 5 + a + f)

    return exists(
        *(t >= 0 for t in (f, w, h, g)), p > 0, q > p, win(0), Not(win(p)), win(q)
    )


@cache
def gain(A, B):
    if A == B:
        return 0
    p, f, w, h, g, T = Reals("p f w h g T")
    R = 5 + p + f
    for i, c in enumerate([R, T]):
        if exists(
            *(t >= 0 for t in (p, f, w, h, g)),
            c <= R,
            cheaper(A, p, f, w, h, g, c),
            Not(cheaper(B, p, f, w, h, g, c)),
        ):
            return 2 - i
    return 0


def trace(P, p, f, w=0, h=0, g=0):
    def bill(U):
        return [loss(r, p, f, w, h, g) for r in U]

    r = min(P, key=lambda u: (max(bill(u)), u))
    V = bill(r)
    return [
        str(p),
        str(5 + p + f),
        P[r],
        list(map(str, V)),
        [i for i, v in enumerate(V) if v == max(V)],
    ]


def run(times, inputs):
    # Ratify the old panels on their exact layouts.
    for req, S, records in past(54, "flags"):
        for kind, n, back, _, rows in records:
            if kind == "once":
                continue
            P = policies(
                req, tuple(S), kind, n, None if back is None else (back,), "once", n
            )
            for x, path in rows:
                assert P[tuple(map(tuple, x))] == tuple(map(tuple, path))
    # Compress equal coefficient tables across the labelled instances.
    tables = {}
    rows = []
    t = Counter()
    for req, S, cap, r in product(
        (2, 3), combinations(range(3), 2), range(1, 4), range(1, 4)
    ):
        for back in (None, (S[0],), (S[1],)):
            Qs = {}
            names = []
            for kind, mode in product(
                ("joint", "drain", "busy", "first"), ("once", "arm", "job")
            ):
                P = policies(req, S, kind, cap, back, mode, r)
                K = frontier(P)
                for U in K:
                    # In any strict policy, starting without 4 precludes adding 4.
                    if U[0][1] == 0:
                        assert all(
                            u[1] == 0 or all(a >= b for a, b in zip(u[:3], (5, 1, 1)))
                            for u in U
                        )
                Qs[kind, mode] = K
                i = tables.setdefault(K, len(tables))
                names.append(i)
                if split(K):
                    t["split", kind, mode, int(back is None), cap, r] += 1
                if mode == "arm":
                    A = Qs[kind, "once"]
                    assert gain(A, K) == gain(K, A) == 0
                if mode == "job":
                    A = Qs[kind, "once"]
                    assert gain(K, A) == 0
            rows.append([req, S, cap, r, back, names])
            for mode in ("once", "arm", "job"):
                F = Qs["first", mode]
                B = Qs["busy", mode]
                t["busy", mode, int(back is None), cap, r, gain(B, F), gain(F, B)] += 1
    traces = []
    for req, kind, S, cap, ret, f in [
        (2, "drain", (0, 1), 1, 1, Q(7, 4)),
        (2, "busy", (0, 1), 2, 1, Q(0)),
        (2, "first", (0, 1), 2, 1, Q(0)),
        (3, "drain", (1, 2), 1, 1, Q(7, 4)),
    ]:
        for mode in ("once", "arm", "job"):
            P = policies(req, S, kind, cap, None, mode, ret)
            traces.append(
                [
                    req,
                    kind,
                    S,
                    cap,
                    ret,
                    str(f),
                    mode,
                    [
                        trace(P, p, f)
                        for p in (
                            Q(0),
                            Q(1, 8),
                            Q(1, 4),
                            Q(1, 2),
                            Q(1),
                            Q(5, 4),
                            Q(2),
                            Q(3),
                        )
                    ],
                ]
            )
    return {
        "sets": list(tables),
        "can_split": [split(K) for K in tables],
        "cases": rows,
        "comparisons": [[*k, v] for k, v in sorted(t.items())],
        "branches": traces,
    }
