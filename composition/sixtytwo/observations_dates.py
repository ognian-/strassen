"""Tail recurrence on 232, then one or two independently noisy clocks."""

from fractions import Fraction as Q
from functools import cache
from itertools import product

from ..fiftysix.markerdates import solve as honest
from ..sixtyone.observations_deadlines import solve
from ..sixtyone.observations_starts import changes, starts, trips, value
from ._write import emit


def tails(p):
    target = (2, 3, 2)
    G = trips((0, 1), "first", 2, 1)
    # Collapse charges for stops with strictly fewer than two mismatches.
    V = {q: 0 if changes(q, target) == 2 else -100 for q in G}
    rows = []
    for t in range(1, 10):
        V = {
            q: min(
                max(
                    V[z] + p * starts(q, z) + changes(q, z),
                    p * starts(q, r) + changes(q, r)
                    if changes(r, target) == 2
                    else -100,
                )
                for r, _, z in L
                if changes(z, target) < 3 and changes(r, target) <= 2
            )
            for q, L in G.items()
        }
        for q in V:
            if changes(q, target) == 2:
                V[q] = max(0, V[q])
        if t >= 6:
            guess = (
                [
                    8 + 2 * p,
                    min(5 + 3 * p, 8 + p),
                    7 + 2 * p,
                    7 + 2 * p,
                    8 + 2 * p,
                    8 + p,
                ]
                if t % 2 == 0
                else [
                    min(6 + 4 * p, 9 + 2 * p),
                    9 + 2 * p,
                    8 + 3 * p,
                    8 + 2 * p,
                    9 + 2 * p,
                    9 + 2 * p,
                ]
            )
            assert list(V.values()) == [z + ((t - 6) // 2) * (2 + p) for z in guess]
        rows.append(list(map(str, V.values())))
    return rows


def dips(m):
    n = 14 * m * m
    k = 48 * n
    f = 7 * n // 2 + 6
    s = 1 + 4 * n // 7
    D = Q(1) + 2 * f + k - 4 - Q(20 * n, 7) + Q(1, 3)
    first = Q(f - 6, n + m - 1) - 2
    report = []
    for j in range(n, n + m):
        for off in (0, 1):
            p = Q(f - 6, j) - 2 + Q(2 * off, n)
            actual = value(k, p, f, R=2)
            quotes = [(k + 1) * p, s * p + D, (s + 1) * p + D - first - Q(1, 10)]
            margins = [5 + f + min(quotes[:i]) - actual for i in [2, 3]]
            assert all((u > 0) == (off == 0) and u for u in margins), (
                m,
                p,
                actual,
                quotes,
            )
            report.append(
                [j, str(p), str(actual), *map(str, margins), quotes.index(min(quotes))]
            )
    return [n, k, f, s, str(D), report]


def dual(a, b, h, shared):
    @cache
    def ask(S, t):
        if not S:
            return True
        if any(
            all(A[i] == u and B[j] == v for i, j, c, d in S)
            for u, v in product((0, 1), repeat=2)
        ):
            return True
        if t == h:
            return False
        for k, n in enumerate([a, b]):
            for m in range(n):
                ok = True
                for bit in (0, 1):
                    T = []
                    for i, j, c, d in S:
                        err = ((i, j)[k] == m) != bit
                        r = c + (err and k == 0)
                        s = d + (err and k == 1)
                        if r + s <= 1 if shared else max(r, s) <= 1:
                            T.append((i, j, r, s))
                    if not ask(tuple(T), t + 1):
                        ok = False
                        break
                if ok:
                    return True
        return False

    A = [0] * (a // 2) + [1] * (a - a // 2)
    B = [0] * (b // 2) + [1] * (b - b // 2)
    return ask(tuple((i, j, 0, 0) for i, j in product(range(a), range(b))), 0)


def clocks():
    dates = [(-1, 7, 3), (7, -1, 7), (5, 4, 7), (-1, 6, 5)]
    assignments = []
    for calendar in product(range(2), repeat=7):
        both = []
        for b in range(2):
            times = [i + 1 for i, x in enumerate(calendar) if x == b]
            D = tuple(
                tuple(-1 if d < 0 else sum(x <= d for x in times) for d in v)
                for v in dates[b : b + 3]
            )
            ok = solve(D, len(times))
            assert (ok is not None) == honest(D, len(times))[0]
            both.append(int(ok is not None))
        assignments.append(both)
    cases = [
        [i, j, h, dual(i, j, h, True), dual(i, j, h, False)]
        for i, j in [(2, 2), (3, 3), (4, 2)]
        for h in (4, 5, 6)
    ]
    return {
        "calendar": [
            [v, assignments.count(list(v))] for v in product([0, 1], repeat=2)
        ],
        "deadline": dates,
        "independent": cases,
    }


def run():
    return {
        "tails": [tails(Q(i, 20)) for i in range(27, 34)],
        "prices": [dips(m) for m in (1, 2)],
        "channels": clocks(),
    }


if __name__ == "__main__":
    emit(run)
