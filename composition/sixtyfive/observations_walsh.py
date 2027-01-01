"""One leading singleton, shared opposite address matches, then exact rank-one valuations."""

from functools import lru_cache
from itertools import combinations as choose
from itertools import product

from ..sixtyfour.observations_walsh import score
from ._write import emit

T = (1, 2, 1, 1)


def singular(t, c):
    return not (((t[0] ^ t[1]) & (c[0] ^ c[1])).bit_count() % 2)


def columns(top):
    C = []
    for x, y in choose(range(16), 2):
        if top:
            if score(T, (x, y, -1, -1)) == 1:
                C.append((x, y, -1, -1))
        else:
            for a in (1, -1):
                if score(T, (x, y, a, -a)) == 1:
                    C.append((x, y, a, -a))
    if top:
        for x in range(16):
            if score(T, (x, x, 1, 0)) == 1:
                C.append((x, x, 1, 0))
    U = (1 << len(C)) - 1
    for x, y in choose(range(16), 2):
        c = (x, y, 1, -1)
        if not score(T, c) and singular(T, c):
            C.append(c)
    return C, U


def cycle(D, lower, upper):
    def flags(t, c):
        x, y, a, b = t
        i, j = c[:2]
        assert singular(t, c)
        return [
            int(a + b * (1 - 2 * (((x ^ y) & i).bit_count() % 2)) == 0),
            int(((i ^ j) & x).bit_count() % 2 == 0),
        ]

    R = sorted(
        [[flags(t, lower), sum(flags(t, c) == [1, 0] for c in upper)] for t in D]
    )
    assert R == [[[0, 1], 4], [[1, 1], 2]]
    return R


def solve(top):
    C, U = columns(top)
    V = ((1 << len(C)) - 1) ^ U
    N = [
        sum((x in t[:2] or y in t[:2]) << i for i, t in enumerate(C)) for x, y, *_ in C
    ]

    @lru_cache(None)
    def ok(S, A, B):
        if not A:
            S &= V
        if not B:
            S &= U
        if (S & U).bit_count() < A or (S & V).bit_count() < B:
            return False
        if not A + B:
            return True
        h = S.bit_length() - 1
        return ok(S & ~N[h], A - ((U >> h) & 1), B - ((V >> h) & 1)) or ok(
            S ^ (1 << h), A, B
        )

    R = [[], [], []]
    for x, y in choose(range(3, 16), 2):
        for a, b in product([1, -1], repeat=2):
            t = (x, y, a, b)
            hi = sum((score(t, c) == 1) << i for i, c in enumerate(C)) & U
            lo = sum(
                (score(t, c) == 0 and singular(t, c)) << i for i, c in enumerate(C)
            )
            R[1].append(((1 << x) | (1 << y), hi | (lo & V), t))
            if a == 1:
                R[0].append(((1 << x) | (1 << y), lo, t))
    for x in range(3, 16):
        for a in (1, -1):
            t = (x, x, a, 0)
            H = sum((score(t, c) == 1) << i for i, c in enumerate(C))
            B = sum((score(t, c) == 0) << i for i, c in enumerate(C))
            R[2].append((1 << x, H & U | B & V, t))
            if not top:
                R[2].append((1 << x, B, t))
    M = [sum((x in t[:2]) << i for i, t in enumerate(C)) for x in range(16)]
    anchors = (
        [(3, 4, s, 1) for s in (1, -1)]
        + [(4, z, 1, s) for z in (5, 7) for s in (1, -1)]
        + [(4, 8, 1, 1)]
    )

    def test(m):
        return m.bit_count() >= 7 and sum(bool(m & v) for v in M) >= 14 - 2 * top

    def go(task, u, m, A, path, counts, matches):
        counts[len(task)] += 1
        if not task:
            wins = [d for d in range(3) if ok(m, 7 - d, d)]
            if wins:
                assert not top and wins == [1] and m.bit_count() == 7 and len(path) == 5
                (lower,) = [c for i, c in enumerate(C) if m & V & 1 << i]
                upper = [c for i, c in enumerate(C) if m & U & 1 << i]
                matches.append([path, lower, upper, cycle(path[2:4], lower, upper)])
            return
        k, *rest = task
        for i, (r, v, t) in enumerate(A[k]):
            if r & u or not test(m & v):
                continue
            D = A[:]
            D[k] = A[k][i + 1 :]
            go(rest, u | r, v & m, D, path + [t], counts, matches)

    answer = []
    for job in ([1, 1], [1, 0, 0, 2]):
        counts = [0] * (len(job) + 1)
        matches = []
        for t in anchors:
            ((u, m, _),) = [p for p in R[1] if p[2] == t]
            go(job, u, m, R, [t], counts, matches)
        answer.append([job, counts, matches])
    return {
        "upper": top,
        "columns": [U.bit_count(), V.bit_count()],
        "anchors": anchors,
        "results": answer,
    }


def run():
    return [solve(False), solve(True)]


if __name__ == "__main__":
    emit(run)
