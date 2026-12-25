"""Waiting jobs during a return signal. Buy arms once along each path."""

from functools import cache
from itertools import product

from ..fiftythree.waiters import paths, regions, tariffs
from .common import old


def legal(q, S):
    return all(len({(v, i == j) for i, v in enumerate(q)}) == 3 for j in S)


def moves(q, r):
    return {i for i in range(3) if q[i] != r[i]}


def row(req, seq, n, g):
    arms = set().union(*seq)
    q = seq[-1]
    return (
        sum(arms - {4}) + int(len(set(q)) == 2),
        int(4 in arms),
        sum(a != b for a, b in zip(q, (2, 3, req))),
        n,
        g,
    )


def generate(req, S, kind, cap, back=None):
    k = 3 - sum(S)
    choices = {}
    tuples = list(product((2, 3, 4), repeat=3))
    for q in tuples:
        if not legal(q, S) or len(set(q)) != 2:
            continue
        for r in tuples:
            if not legal(r, [k]) or len(set(r)) != 2:
                continue
            A = moves(q, r)
            if len(A) > cap:
                continue
            ab = (row(req, [q], 0, 0), row(req, [q, r], len(A), int(kind != "once")))
            if kind == "once":
                choices.setdefault(ab, (q, r))
                continue
            # Paid arm sets, actual started jobs and current assignment.
            if kind == "joint":
                starts = [([q], set(), q)]
            elif kind in ("busy", "drain"):
                starts = [([q, r], A, r)]
            elif kind == "first":
                starts = []
                for i in sorted(A):
                    t = tuple(y if h == i else x for h, (x, y) in enumerate(zip(q, r)))
                    starts.append(([q, t], {i}, t))
            else:
                raise ValueError(kind)
            for seq, B, t in starts:
                for z in tuples:
                    if not legal(z, S if back is None else [back]) or len(set(z)) != 2:
                        continue
                    L = moves(t, z)
                    if len(L) > cap or kind in ("busy", "first") and B & L:
                        continue
                    key = (*ab, row(req, seq + [z], len(B) + len(L), 1))
                    choices.setdefault(key, (q, r, t, z))
    return choices


def loss(r, p, f, w, h, g):
    a, b, c, d, e = r
    return a + b * p + c * f + d * w + h + e * g


def threshold(rows, f, w, h, g):
    # Return None for no strict win. -1 denotes all nonnegative p.
    low = -1
    for r in rows:
        b = r[1]
        cut = loss(r, 0, f, w, h, g) - 5 - f
        if b:
            if cut >= 0:
                return None
        else:
            low = max(low, cut)
    return low


@cache
def reduce(keys):
    from z3 import And, Reals, SolverFor, sat, unsat

    x = Reals("p f w h g")
    R = 5 + x[0] + x[1]
    P = {rows: And(*(loss(r, *x) < R for r in rows)) for rows in keys}
    F = SolverFor("QF_LRA")
    F.add(*(t >= 0 for t in x))
    kept = set(keys)
    for k in reversed(keys):
        q = F.check(P[k], *(~P[y] for y in sorted(kept - {k})))
        if q == unsat:
            kept.remove(k)
        else:
            assert q == sat
    return sorted(kept)


def frontier(P):
    K = sorted(P)

    def weak(U, V):
        return all(any(all(x <= y for x, y in zip(r, s)) for s in V) for r in U)

    K = [
        U
        for U in K
        if not any(U != V and (V < U or not weak(U, V)) and weak(V, U) for V in K)
    ]
    return reduce(tuple(K))


def formula(req, S, kind, cap, p, f, w, h, g):
    from z3 import And, Or

    A = S == (req - 2, 2)
    H = h + (0 if kind == "once" else g)
    if kind in ("once", "joint"):
        high = p > 1 + H + w if A else And(p > 1 + H, p > 1 + H + w - f)
        low = And(H + f < 2, H + w < 2) if not A and req == 2 else H + w + f < 2
        extra = And(not A, req == 3, cap > 1, H + f < 2, 1 + H + 2 * w < f)
    elif kind == "drain":
        high = And(p > 1 + H + w, p > 1 + H + 2 * w - f) if A else p > 1 + H + 2 * w
        low = And(H + f + w < 2, H + 2 * w < 2) if A and req == 2 else H + f + 2 * w < 2
        extra = And(A, req == 3, cap > 1, H + f + w < 2, 1 + H + 3 * w < f)
    else:
        if cap == 1:
            return False
        high = (
            And(p > 1 + h + 2 * f, p > 1 + H + 2 * w, p > 1 + H + 3 * w - f)
            if A
            else And(p > 1 + h + f, p > 1 + H + 3 * w)
        )
        low = (
            And(h + 2 * f < 2, H + f + (2 * req - 3) * w < 2, H + 3 * w < 2)
            if A
            else And(H + f + 3 * w < 2, Or(req == 2, h + 2 * f < 2))
        )
        extra = False
    return Or(high, low, extra)


@cache
def classify(req, S, kind, cap, K):
    from z3 import And, Or, Reals, SolverFor, Xor, unsat

    x = Reals("p f w h g")
    R = 5 + x[0] + x[1]
    direct = Or(*(And(*(loss(r, *x) < R for r in rows)) for rows in K))
    F = SolverFor("QF_LRA")
    F.add(*(t >= 0 for t in x))
    F.add(Xor(formula(req, S, kind, cap, *x), direct))
    assert F.check() == unsat, (req, S, kind, cap, F.model())
    return True


def record(req, S, kind, cap, back):
    P = generate(req, S, kind, cap, back)
    K = frontier(P)
    if back is None:
        assert classify(req, S, kind, cap, tuple(K))
    return [kind, cap, back, len(P), [[r, P[r]] for r in K]]


def run(times, inputs):
    result = []
    for req, S, records in old("waiters"):
        S = tuple(S)
        logs = []
        for cap in (1, 3):
            old_keys = records[cap - 1][1]
            assert all(tuple(y) in paths(req, S, cap, cap == 1) for y, _ in old_keys)
            for p, f, w, h in product(range(7), repeat=4):
                yes = any(max(tariffs(y, p, f, w, h)) < 5 + p + f for y, _ in old_keys)
                assert yes == regions(req, S, p, f, w, h, cap == 3)
            for kind in ("once", "joint", "drain", "busy", "first"):
                for back in (None,) if kind == "once" else (None, *S):
                    logs.append(record(req, S, kind, cap, back))
        result.append([req, S, logs])
    return result
