"""Classify every first-length whole-lane obstruction."""

from itertools import combinations, product

from ..fiftythree.relays import live, oracle


def compatible(i, j):
    return min(i[1], j[1]) <= max(i[0], j[0])


def obstructions(F, a, b, c):
    for t, (x, y) in enumerate(((a, b), (b, a))):
        P = [I for I in F if I[-1] == t]
        Q = [I for I in F if I[-1] != t]
        if len(P) != x + c + 1 or len(Q) != y + 1:
            continue
        if any(compatible(I, J) for I, J in combinations(Q, 2)):
            continue
        edges = [
            (i, j) for i, j in combinations(range(len(P)), 2) if compatible(P[i], P[j])
        ]
        if len(edges) != 1:
            continue
        i, j = edges[0]
        if any(compatible(J, V) for h, J in enumerate(P) if h not in (i, j) for V in Q):
            continue
        left = {k for k, V in enumerate(Q) if compatible(V, P[i])}
        right = {k for k, V in enumerate(Q) if compatible(V, P[j])}
        if left and right and not left & right:
            return t


def shortest(a, b, c):
    x, y, t = (a, b, 0) if b else (b, a, 1)
    assert y and c
    return tuple(
        sorted(
            [(0, 3, t), (4, 7, t), (1, 4, 1 - t), (3, 6, 1 - t)]
            + [(2, 5, t)] * (x + c - 1)
            + [(2, 5, 1 - t)] * (y - 1)
        )
    )


def ladder(a, b, c, k):
    x, y, t = (a, b, 0) if a else (b, a, 1)
    assert x and c and k > 0
    z = 2 * k + 1
    return tuple(
        sorted(
            [(0, z + 2, t)] * (x - 1)
            + [(0, z + 2, 1 - t)] * (y + c - 1)
            + [(i, i + 2, t if 0 < i < z else 1 - t) for i in range(z + 1)]
        )
    )


def check(F, a, b, c):
    assert oracle(F)[1](a, b, c - 1) is None
    assert all(
        oracle(F[:i] + F[i + 1 :])[1](a, b, c - 1) is not None for i in range(len(F))
    )
    assert all(u <= a + c and v <= b + c and u + v <= a + b + c for u, v in live(F))


def audit(n):
    rows = {
        (a, b, n - 2 - a - b): [0, 0, 0] for a in range(n - 2) for b in range(n - 2 - a)
    }
    count = 0
    for R in product(*(range(i + 1, n + 1) for i in range(n))):
        for P in product(range(2), repeat=n - 1):
            count += 1
            F = tuple((i, r, t) for i, (r, t) in enumerate(zip(R, (0, *P))))
            H = live(F)
            X = max(row[0] for row in H)
            Y = max(row[1] for row in H)
            peak, test = oracle(F)
            if peak > n - 2:
                continue
            for (a, b, c), z in rows.items():
                if X > a + c or Y > b + c:
                    continue
                z[0] += 1
                u = obstructions(F, a, b, c)
                ans = test(a, b, c - 1)
                assert (u is None) == (ans is not None), (F, a, b, c, u, ans)
                if u is not None:
                    z[1 + u] += 1
    return [n, count, sorted(rows.items())]


def run(times, inputs):
    ext = []
    for a, b, c in ((1, 0, 1), (1, 1, 1), (1, 1, 2), (0, 3, 2), (3, 2, 2), (1, 1, 11)):
        s = shortest(a, b, c)
        check(s, a, b, c)
        assert obstructions(s, a, b, c) in (0, 1)
        seq = []
        for k in (1, 2, 5, 10, 25):
            F = ladder(a, b, c, k)
            check(F, a, b, c)
            seq.append([k, len(F)])
        ext.append([[a, b, c], s, seq])
    return {"minimum": [audit(n) for n in range(3, 7)], "arbitrary": ext}
