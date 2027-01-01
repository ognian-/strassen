"""One truthful path identifies an adaptive calendar. First quotes on 232."""

from fractions import Fraction as Q
from functools import cache
from itertools import product

from ..sixtyone.observations_starts import value
from ..sixtytwo.observations_dates import dual
from ._write import emit


def deadline(L, h):
    root = tuple(tuple((i, 0) for i in range(len(V))) for V in L)

    def paid(k, B, t):
        return not B or any(
            all((j < 2 or e) and L[k][i][j] >= t for i, e in B) for j in range(3)
        )

    def ask(B, m, t):
        return tuple((i, e + u) for i, e in B if e + (u := int((i == m) != t)) <= 1)

    policy = {}

    @cache
    def solve(A, B, t):
        T = [() if paid(k, V, t) else V for k, V in enumerate((A, B))]
        if not any(T):
            return True
        if t >= h:
            return False
        for k, V in enumerate(T):
            for m, _ in V:
                R = [T[:k] + [ask(V, m, b)] + T[k + 1 :] for b in (0, 1)]
                if all(not A[k] or solve(*A, t + 1) for A in R):
                    policy[(A, B, t)] = (k, m, R)
                    return True
        return False

    if not solve(*root, 0):
        return None
    leaves = []

    def label(A, B, t, path):
        if (A, B, t) not in policy:
            leaves.append(path)
            return
        k, m, R = policy[A, B, t]
        for c, V in enumerate(R):
            if V[k]:
                label(*V, t + 1, path + [[k, m, c]])

    label(*root, 0, [])
    return leaves


def calendars(L, h):
    answers = []
    for order in product((0, 1), repeat=h):
        for k in range(2):
            D = tuple(
                tuple(-1 if d < 0 else order[:d].count(k) for d in x) for x in L[k]
            )
            if not one(D, order.count(k)):
                break
        else:
            answers.append(order)
    return answers


@cache
def one(D, h):
    return deadline([D, ()], h) is not None


def tariffs():
    from ..sixtyone.observations_starts import changes, trips

    for R in [2, 3]:
        F = (2, 3, R)
        for q, G in trips((1, 2) if R == 3 else (0, 1), "first", 2, 1).items():
            if 4 not in q:
                assert all(
                    4 in r and 4 in t and 4 in z and changes(q, F) <= changes(z, F)
                    for r, t, z in G
                )
    N = 64
    f = 7 * N // 2 + 6
    k = 48 * N
    H = N

    def balance(j):
        return Q(f - 6, j) - 2

    def continuous(p):
        return 6 + 2 * f + k + H + p + f - 4 - 2 * (f - 6) / (p + 2)

    def quote(j):
        s = 1 + round(Q(2 * j * j, f - 6))
        return s, continuous(balance(j)) + Q(1, 4) - 5 - f - s * balance(j)

    labels = list(range(62, 68))
    lines = list(map(quote, labels))
    rows = []
    for j in labels:
        for i in [0, 1]:
            p = balance(j) + Q(2 * i, N)
            service = value(k, p, f, R=2) + H
            estimate = min(
                max(
                    6 + 3 * f + k + H + p - 4 - 2 * l, 6 + 2 * f + k + H + p + 2 + l * p
                )
                for l in labels
            )
            assert service == estimate
            quotes = [s * p + D for s, D in lines] + [(k + 1) * p]
            W = 5 + f + min(quotes) - service
            assert bool(W > 0) == (i == 0) and W
            rows.append([j, i, str(p), str(service), str(W), quotes.index(min(quotes))])
    return {"lines": [[s, str(D)] for s, D in lines], "comparisons": rows}


def run():
    old = [(-1, 7, 3), (7, -1, 7), (5, 4, 7), (-1, 6, 5)]
    banks = [old[:3], old[1:]]
    counts = []
    for h in range(4, 8):
        D = [[tuple(min(h, d) for d in x) for x in V] for V in banks]
        R = deadline(D, h)
        counts.append([h, len(calendars(D, h)), None if R is None else len(R)])
    assert counts[-1][1] == 73
    controls = [
        [n, m, h, dual(n, m, h, True), dual(n, m, h, False)]
        for n, m in [(2, 2), (4, 2)]
        for h in (5, 6)
    ]
    return {"proof": tariffs(), "calendars": counts, "steps": R, "pooled": controls}


if __name__ == "__main__":
    emit(run)
