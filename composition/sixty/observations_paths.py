"""When moving every stopping ball costs more than assigning its anchor."""

from collections import Counter
from functools import reduce
from itertools import combinations
from operator import xor

from ..fiftyeight._observations_six import bound, permit
from ..fiftyfive.booleans import cap
from ..fiftynine.lastcut import change
from ..fiftysix.firstballs import audit, ball, send
from ..fortyseven.common import past


def six():
    low = past(58, "observations")["paths"]["low"]
    earlier = past(59, "lastcut")
    high = earlier["pieces"]
    cells = []
    for n, V in low + high:
        sizes = tuple(map(max, zip(*(permit(tuple(v)) for v in V), strict=True)))
        assert bound(sizes) == n < 64
        cells.append(n)
    transcript = audit(6, change)
    assert transcript == earlier["audit"]
    return {
        "cells": cells,
        "audit": transcript,
        "matching": earlier["matching"]["spectrum"],
    }


def code(n):
    return tuple(
        x
        for x in range(1 << n)
        if reduce(xor, (j + 1 for j in range(n) if x >> j & 1), 0) == 0
    )


def replay(groups, switch):
    def cover(cells):
        return {x: c for c in cells for x in ball(7, c)}

    old = [cover(g) for g in groups]
    assert set(old[0]).isdisjoint(old[1]) and all(len(k) == 64 for k in old)
    fresh = None if switch is None else [cover(g) for g in switch]
    if fresh is not None:
        assert all(o.keys() == n.keys() for o, n in zip(old, fresh, strict=True))

    def policy(x, read):
        side = read(x in old[1])
        if read(x in old[side], True):
            b = send(groups[side].index(old[side][x]), lambda v: read(v, True), 3)
            return groups[side][b], 1
        other = 1 - side
        if switch is None:
            R = sorted(old[other])
            return R[send(R.index(x), read, 6)], 0
        b = send(switch[other].index(fresh[other][x]), read, 3)
        return switch[other][b], 1

    return audit(7, policy)


def classify():
    C = code(7)
    assert len(C) == 16 and len(set.union(*(ball(7, c) for c in C))) == 128
    need = {
        c: [
            sum(1 << j for j, t in enumerate(C) if ((c ^ t) ^ e).bit_count() <= 2)
            for e in [1, 2, 4, 8, 16, 32, 64]
        ]
        for c in C
    }

    def slots(A):
        m = sum(1 << C.index(x) for x in A)
        return [[c ^ (1 << j) for j, d in enumerate(need[c]) if d & m == d] for c in A]

    result = []
    tests = []
    for k in range(1, 9):
        n = hits = 0
        for Y in combinations(C[1:], k - 1):
            A = (0, *Y)
            n += 1
            L = slots(A)
            if not all(L):
                continue
            hits += 1
            assert k == 8 and all(len(t) == 1 for t in L)
            B = tuple(c for c in C if c not in A)
            M = slots(B)
            assert all(len(t) == 1 for t in M)
            U, V = [[z for (z,) in Z] for Z in [L, M]]
            for O, T in [(A, U), (B, V)]:
                assert len(set(O)) == len(set(T)) == 8
                word = Counter((x ^ y).bit_count() for x, y in combinations(T, 2))
                if word[1]:
                    assert word == {1: 12, 2: 12, 3: 4}
                    free = reduce(int.__or__, (x ^ T[0] for x in T), 0)
                    assert free.bit_count() == 3 and free in C
                    assert len(set.union(*(ball(7, c) for c in T))) == 40
                else:
                    assert (
                        min(word) == 3
                        and len({x ^ y for x, y in zip(O, T, strict=True)}) == 1
                    )
                    assert len(set.union(*(ball(7, c) for c in T))) == 64
            ok = all((x ^ y).bit_count() >= 3 for x, y in combinations(U, 2))
            assert ok == all((x ^ y).bit_count() >= 3 for x, y in combinations(V, 2))
            result.append([A, B, U, V, ok])
        tests.append([k, n, hits])
    return tests, result


def cut(result):
    C = code(7)
    lower = C[:8]
    upper = C[8:]
    spare = [c ^ 64 for c in upper]
    assert set(spare).isdisjoint(set.union(*(ball(6, c) for c in lower)))
    data = {tuple(B): dict(zip(B, V, strict=True)) for _, B, _, V, _ in result}
    L = tuple(ball(6, c) for c in range(64))
    counts = Counter()
    for Z in combinations(lower[1:], 3):
        A = (0, *Z)
        B = tuple(c for c in lower if c not in A)
        H = set.union(*(L[c] for c in A))
        options = {c: [j for j in L[c ^ 64] if L[j].isdisjoint(H)] for c in upper}
        for X in combinations(upper, 4):
            W = data.get(B + X)
            six = all(options[c] for c in X)
            if six:
                assert all(len(options[c]) == 1 for c in X)
                u = [options[c][0] for c in X]
                packed = len(set.union(*(L[c] for c in u))) == 28
                v = (
                    0
                    if not W
                    else sum((W[x] & 63) == y for x, y in zip(X, u, strict=True))
                )
                counts[2 if packed else 1, int(bool(W)), v] += 1
            else:
                assert W is None
                counts[0, 0, 0] += 1
    return [[*k, v] for k, v in sorted(counts.items())]


def run():
    control = six()
    tests, result = classify()
    packed = [x for x in result if x[-1]]
    assert len(result) == 35 and len(packed) == 7
    A, B, U, V, _ = packed[0]
    D, E, *_ = next(x for x in result if not x[-1])
    bills = [replay([A, B], [U, V]), replay([D, E], None), replay([D, E], [D, E])]
    kraft = [(1 << (5 - d)) * cap(7, d) for d in range(6)]
    assert max(kraft) == 64
    return {
        "prior": control,
        "through_eight": tests,
        "matching": result,
        "audit": bills,
        "puncture": cut(result),
        "kraft": kraft,
    }
