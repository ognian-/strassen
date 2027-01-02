"""One private scheduling bit, two banks. Explore all reply branches independently."""

from collections import Counter

from ..fiftyseven.choicesbase import past
from ._write import emit


def experiment(u, fixed, short):
    n = 2 * u - 2
    d = 2 * u + 1
    high = 10 * u
    A = range(n)
    B = range(n, n + u)
    m = u - 1 if short else n
    R = range(1, m + 1)
    I = (
        [(2, -1, high)]
        + [(high, -1, high if short else -1)] * m
        + [(-1, high, high)] * m
    )
    II = [(d, -1, high)] * n + [(-1, high, -1)] * u

    def policy(q, first):
        if first:
            # First answer was yes. One test on q and then only spent clients.
            if (yield 0):
                return 0
            if short:
                return 2
            for i in R:
                if (yield i):
                    return 0
            return 2
        for i in R:
            a = yield i
            b = yield i
            if a and b:
                return 0
            if a != b:
                if (yield i):
                    return 0
                for j in R:
                    if j > i and (yield j):
                        return 0
                return 2
        return 2 if (yield q) else 1

    def other(busy):
        if busy:
            for i in A:
                if (yield i):
                    if (yield i):
                        return 0
                    for j in B:
                        if (yield j):
                            return 1
                    return 2
            for i in A:
                if (yield i):
                    return 2 if (yield i) else 1
            return 1
        for i in B:
            a = yield i
            b = yield i
            if a and b:
                return 1
            if a != b:
                if (yield i):
                    return 1
                for j in B:
                    if j > i and (yield j):
                        return 1
                return 2
        return 0

    def replay(bank, f, start, skip):
        counts = Counter()

        def step(path, S):
            g = f()
            try:
                i = next(g)
                for b in path:
                    i = g.send(b)
            except StopIteration as e:
                j = e.value
                t = start + len(path)
                assert all(bank[k][j] >= t and (j != 2 or a) for k, a in S)
                counts[len(path), j] += 1
                return
            for b in (0, 1):
                V = [(k, w) for k, a in S if (w := a + int((i == k) != b)) <= 1]
                if V:
                    step(path + [b], V)

        step([], skip)
        return [[a, b, c] for (a, b), c in sorted(counts.items())]

    L = []
    for first in (False, True):
        busy = fixed or first
        V = replay(
            II, lambda b=busy: other(b), 1 + busy, list(enumerate([0] * len(II)))
        )
        start = 1 if first else 1 + max(a for a, _, _ in V) + fixed
        W = replay(
            I,
            lambda b=first: policy(0, b),
            start,
            [(k, int((k == 0) != first)) for k in range(len(I))],
        )
        slots = max(a for a, _, _ in W) + max(a for a, _, _ in V) + 1
        L.append([int(first), slots, W, V])
    fixed_bound = 2 * m + 2 + 2 * n + 1
    adaptive = max(1 + 2 * u + 1 + 2 * m + 1, 2 + 2 * n + 1 + (0 if short else m))
    assert max(t[1] for t in L) <= (fixed_bound if fixed else adaptive)
    return [fixed, short, u, fixed_bound, adaptive, L]


def run():
    return {
        "runs": [
            experiment(u, f, s)
            for s in [False, True]
            for u in (4, 6, 9, 16)
            for f in (False, True)
        ],
        "old": past(64, "observations_banks")["unpooled"][-1][0:3],
        "small": past(64, "observations_banks")["pooled"],
    }


if __name__ == "__main__":
    emit(run)
