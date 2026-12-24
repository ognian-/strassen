"""Opposite moments after a six-slot 1+5 projection."""

from functools import cache
from itertools import combinations, product
from math import gcd

from ..fifty.wires import reduce_rows


def rank(*t):
    return len(reduce_rows(t))


def matching(n, allowed):
    @cache
    def solve(s):
        if not s:
            return ()
        i = s[0]
        u = solve(s[1:])
        for j in s[1:]:
            if (i, j) in allowed:
                z = ((i, j),) + solve(tuple(k for k in s if k not in (i, j)))
                if len(z) > len(u):
                    u = z
        return u

    return solve(tuple(range(n)))


def with_pair(check):
    import sympy as sp

    # The first two positions cancel.
    V = [
        b
        for b in product((0, 1), repeat=5)
        if (any(b[2:]) or b[0] != b[1]) and not sum(x * y for x, y in zip(b, check)) % 2
    ]
    X = [(b[0] - b[1], *b[2:]) for b in V]
    assert len(X) == 14

    def line(v):
        g = gcd(*v) * (1 if next(t for t in v if t) > 0 else -1)
        return tuple(int(k // g) for k in v)

    basic = set()
    planes = {}
    for i, j in combinations(range(len(X)), 2):
        u, v = X[i], X[j]
        if u == v:
            continue
        L = reduce_rows((u, v))
        if len(L) == 1:
            basic.add((i, j))
        elif all(a or b for a, b in zip(u, v)):
            m = tuple(k for k, x in enumerate(X) if rank(*L, x) == 2)
            planes.setdefault(m, (L, set()))[1].add((i, j))
    generic = [len(matching(len(X), basic | t)) for W, t in planes.values()]
    exceptional = set()
    for (U, _), (W, _) in combinations(planes.values(), 2):
        if rank(*U, *W) != 3:
            continue
        v = sp.Matrix([*U, *W]).T.nullspace()[0]
        a = sp.Matrix(U).T * v[:2, :]
        h = sp.ilcm(*(x.q for x in a))
        if all(a):
            exceptional.add(line([int(x * h) for x in a]))
    trials = []
    for a in sorted(exceptional):
        if any(rank(x, a) == 1 for x in X):
            continue
        valid = {
            (i, j)
            for (i, u), (j, v) in combinations(enumerate(X), 2)
            if rank(u, v, a) <= 2 and rank(tuple(x - y for x, y in zip(u, v)), a) == 2
        }
        pairs = matching(len(X), valid)
        trials.append([a, len(pairs), pairs])
    return {
        "parity": check,
        "planes": len(planes),
        "exceptional": len(exceptional),
        "basic": len(basic),
        "generic": max(generic),
        "trials": trials,
    }


def run(times, inputs):
    # A parity check on three, four or five coordinates must include both
    # positions of a balanced pair or neither of them.
    return duplicated(), [
        with_pair(p)
        for p in [(1, 1, 1, 0, 0), (0, 0, 1, 1, 1), (1, 1, 1, 1, 0), (1, 1, 1, 1, 1)]
    ]


def duplicated():
    from collections import Counter

    from .secants import patterns

    B = patterns(444)[1:]
    assert rank(*B) == 5

    def add(i, j):
        return tuple(x + y for x, y in zip(B[i], B[j]))

    assert add(0, 5) == B[6] and add(1, 4) == add(2, 3) == (1, 1, 2, 1, 1)
    # The seven (or six) noncentral patterns have three independent
    # directions. With at most one isolated pattern there cannot be four.
    out = []
    for double in (False, True):
        log = Counter()
        for c in product(range(3), repeat=7 - int(double)):
            if len(set(c)) < 3:
                continue
            groups = [
                {j + int(double) for j, d in enumerate(c) if d == i} for i in range(3)
            ]
            if min(groups[0]) > min(groups[1]) or min(groups[1]) > min(groups[2]):
                continue
            log["partitions"] += 1
            single = [u for u in groups if len(u) == 1]
            if len(single) > 1:
                continue
            log["sizes"] += 1
            T = {5, 6} if double else {0, 5, 6}
            D = {1, 2, 3, 4}
            if any(len(g & r) == 1 for g in groups for r in (T, D)):
                continue
            log["relations"] += 1
            if double:
                large = next(g for g in groups if 5 in g)
                # Four equal images need four partners or the one cancellation.
                if 2 * (len(large) - 2) + (0 if single else 2) < 4:
                    continue
            else:
                pairs = [g for g in groups if g <= D]
                assert len(pairs) == 2 and all(len(g) == 2 for g in pairs)
                if {1, 4} in pairs:
                    log["target"] += 1
                    continue
                log["equal"] += 1
                continue
            raise AssertionError(groups)
        out.append(dict(log))
    return out
