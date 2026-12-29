"""Canonical refinements, signed cube tours and the first informative cut."""

from collections import deque
from itertools import combinations, product
from random import Random


def lists(S, closed):
    return list(zip(S, (*S[1:], *S[:closed])))


def alt(rows, k, closed):
    ans = 0
    for i, j in combinations(range(k), 2):
        for v in range(2):
            B = [w >> i & 1 for w in rows if ((w >> i) ^ (w >> j)) & 1 == v]
            ans += sum(x != y for x, y in lists(B, closed))
    return ans


def refine(S, k, closed):
    steps = [x ^ y for x, y in lists(S, closed)]

    def f(L, M):
        return [i for i in reversed(L) if M >> i & 1] + [
            i for i in L if not (M >> i) & 1
        ]

    L = list(range(k))
    for M in reversed(steps):
        L = f(L, M)
    updates = []
    for M in steps:
        updates.extend(i for i in L if M >> i & 1)
        L = f(L, M)
    return updates


def check(S, k, closed):
    u = refine(S, k, closed)
    assert sum((a ^ b).bit_count() for a, b in lists(S, closed)) == len(u)
    V = alt(S, k, closed)
    A = 0
    for i, j in combinations(range(k), 2):
        L = [b for b in u if b in (i, j)]
        A += sum(a != b for a, b in lists(L, closed))
    assert V == A
    return len(u) + 2 * V


def stable(L, query):
    """Move the subject of a reading to the last half of the line."""
    q = [x for x in L if (query >> (x // 2) & 1) == x % 2]
    w = [x for x in L if x not in q] + q
    return w


def swaps(P, Q):
    moves = []
    for i, a in enumerate(Q):
        j = P.index(a)
        while j > i:
            t = 1 if P[j - 1] < P[j] else -1
            moves.append(t * j)
            P[j], P[j - 1] = P[j - 1], P[j]
            j -= 1
    assert P == Q
    return moves


def read(X):
    w = sum(1 << (x // 2) for x in X)
    if w != (1 << len(X)) - 1 or len({x // 2 for x in X}) != len(X):
        return -1
    return sum((x & 1) << (x // 2) for x in X)


def replay(L, moves):
    P = L.copy()
    k = len(P) // 2
    for t in moves:
        j = abs(t)
        assert 1 <= j < len(P)
        assert (P[j - 1] < P[j]) == (t > 0)
        P[j], P[j - 1] = P[j - 1], P[j]
        yield P, read((P + P)[j : j + k])


def tour(k, closed, home):
    S = [((1 << k) - 1) ^ i ^ (i >> 1) for i in range(1 << k)]
    a = check(S, k, closed)
    free = 5 * (1 << k) - (8 if closed else 4 * k + 5)
    assert a == free
    L = list(range(2 * k))
    if not home:
        for i in S if closed else S[::-1]:
            L = stable(L, i)
    start = L.copy()
    moves = []
    reads = []
    for w in S:
        paid = swaps(L, stable(L, w))
        # The last boundary exchange already exposes the requested set.
        reads.append(
            len(moves)
            + max((i for i, t in enumerate(paid, 1) if abs(t) == k), default=0)
        )
        moves.extend(paid)
        assert read(L[k:]) == w
    if closed:
        moves.extend(swaps(L, start))
    total = free
    if home:
        total = 5 * (1 << k) - 4 * k - 5 + k * (k - 1)
        if closed:
            total += 1 + k * (k - 1)
    assert len(moves) == total
    receipt = {t: i for t, i in zip(reads, S, strict=True)}
    assert len(receipt) == len(S)
    if 0 in receipt:
        assert read(start[k:]) == receipt[0]
    for t, (q, w) in enumerate(replay(start, moves), 1):
        if t in receipt:
            assert abs(moves[t - 1]) == k and w == receipt[t]
    return {"start": start, "word": moves, "read": reads, "total": total}


def direct(k, fixed):
    n = 2 * k
    I = tuple(range(n))
    F = (1 << (1 << k)) - 1
    U = {(I, 0)}
    todo = deque([(I, 0, 0)])
    leave = None
    while todo:
        P, W, d = todo.popleft()
        if W == F:
            if leave is None:
                leave = d
            if P == I:
                return [leave, d, len(U)]
        for t in range(1, n):
            Q = P[: t - 1] + (P[t], P[t - 1]) + P[t + 1 :]
            v = read((Q + Q)[t : t + k]) if not fixed or t == k else -1
            A = (Q, W if v < 0 else W | 1 << v)
            if A not in U:
                U.add(A)
                todo.append((*A, d + 1))
    raise AssertionError


def first(k):
    n = 2 * k
    L = list(range(n))
    result = [None, None]
    for j in range(1, n):
        Q = sorted((j + t) % n for t in range(k))
        R = sorted(j - 1 if a == j else a for a in Q)
        for w in range(1 << k):
            B = [2 * i + (w >> i & 1) for i in range(k)]
            z = 1 + sum(abs(x - y) for x, y in zip(B, R, strict=True))
            s = w.bit_count() % 2
            if not result[s] or z < result[s][0]:
                O = iter(B)
                E = iter(x for x in L if x not in B)
                P = [next(O) if t in R else next(E) for t in L]
                moves = swaps(L.copy(), P)
                moves.append(j if P[j - 1] < P[j] else -j)
                T, v = list(replay(L, moves))[-1]
                assert v == w and len(moves) == z
                back = swaps(T.copy(), L)
                result[s] = [z, w, moves, back]
    return result


def run(times, inputs):
    S = Random(57117)
    cases = 0
    for k in (2, 3, 4, 5, 7, 10):
        for g in range(100):
            W = list(range(1 << k)) if k <= 5 else [0, *[1 << i for i in range(k)]]
            W += [S.randrange(1 << k) for i in range(10)]
            S.shuffle(W)
            for closed in (False, True):
                check(W, k, closed)
            cases += 2
    out = []
    for k in range(2, 11):
        A = [tour(k, c, h) for h, c in product(range(2), repeat=2)]
        if k < 10:
            A = [v["total"] for v in A]
        out.append({"k": k, "tour": A, "first": first(k)})
    return {
        "cases": cases,
        "direct": [[k, direct(k, True), direct(k, False)] for k in (2, 3)],
        "prices": out,
    }
