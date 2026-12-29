"""Neighbouring seven-pair windows at fixed dates, moves and sign convention."""

from functools import cache

import numpy as np
from sympy import Matrix

from ..fiftyfour import _addresses as ad
from ..fortyseven.common import past


def canonical(a):
    return min(a, 16383 - a)


def order_cases():
    code = ad.menu(7, "open")
    O, W = ad.route(7, code)
    _, plan, _ = past(55, "sixanswers")["nondominated"][-1]
    masks = [a for u in plan[2] for a in u]
    assert len(set(masks)) == 6
    return code.split("."), O, W, plan, masks


@cache
def legal():
    """Choose one reduced expression per single-stop order with distinct gates."""
    layers = [{tuple(range(14)): ("", 0)}]
    for _ in range(7):
        states = {}
        for p, (word, gates) in layers[-1].items():
            for i in range(13):
                if gates >> (i % 7) & 1:
                    continue
                q = p[:i] + (p[i + 1], p[i]) + p[i + 2 :]
                B = gates | 1 << (i % 7)
                old = states.setdefault(q, (word + format(i, "x"), B))
                assert old[1] == B
        layers.append(states)
    return layers


def inv(a, b):
    v = [b.index(i) for i in a]
    return sum(x > y for i, x in enumerate(v) for y in v[i + 1 :])


def candidates(O, code):
    S = legal()
    for i in range(1, len(O) - 1):
        p, q = O[i - 1], O[i + 1]
        left, right = code[i - 1 : i + 1]
        moves = len(left) + len(right)
        P = tuple(p)
        Q = tuple(q)
        dist = inv(p, q)
        for a in range(max(1, moves - 7), min(7, moves - 1) + 1):
            for r, (lword, s) in S[a].items():
                t = tuple(P[k] for k in r)
                z = tuple(t.index(k) for k in Q)
                if z not in S[moves - a]:
                    continue
                rword, h = S[moves - a][z]
                if t == tuple(O[i]):
                    continue
                yield i, dist, moves, lword, rword, t, s, h


def replacements(code, O, W):
    start = 7
    opt = []
    for w in code:
        opt.append(start)
        start += len(w)
    assert start == 429
    for i, dist, moves, lword, rword, t, s, h in candidates(O, code):
        A = ad.observe(list(t))
        B = ad.observe(O[i + 1])
        used = [A[k] for k in range(7) if s >> k & 1] + [
            B[k] for k in range(7) if h >> k & 1
        ]
        assert len(used) == moves
        v = W[opt[i - 1] : opt[i - 1] + moves]
        new = {canonical(a) for a in used}
        old = {canonical(a) for a in v}
        gone = [opt[i - 1] + k for k, w in enumerate(v) if canonical(w) not in new]
        added = [a for a in used if canonical(a) not in old]
        yield i, dist, moves, lword, rword, gone, added, len(new) == moves


def minor(R, gone, added):
    M = Matrix(R[np.ix_(added, gone)])
    return int(M.det(method="domain-ge")), M


def modify(R, backup, gone, added, M):
    """Apply the exact inverse of a unit substitution at the vacated places."""
    B = np.array(M.inv().tolist(), dtype=np.int64)
    rows = R[added].copy()
    rows[:, gone] = 0
    z = backup[:, gone] @ B
    U = backup - z @ rows
    U[:, gone] = z
    return U
