"""Price a public set of return dates. Compare isolated mixed vertices."""

from functools import cache
from itertools import permutations

from ..fiftytwo._torus import graph
from ._loads import INC, MASK, physical, table, union
from .barriers import loads


def forecast(a, b, d):
    assert 7 <= a <= d <= b <= 15
    J = 31 + (b == 15)
    return J, max(
        J,
        31 + (a >= 9),
        31 + (d >= 14),
        31 + 2 * (a >= 14 or d == 15),
        31 + 3 * (a == 15),
    )


def trade():
    # A date is bought once before the schedule is known. Every admitted
    # schedule can use any bought date in its eligible interval. Revenue
    # is one for serving a schedule, even if several dates could serve it.
    rows = []
    for z in range(2):
        for h in range(31, 35 if z else 33):
            requests = []
            for a in range(7, 16):
                for b in range(a, 16):
                    hits = [d for d in range(a, b + 1) if forecast(a, b, d)[z] <= h]
                    if hits:
                        assert hits == list(range(a, hits[-1] + 1))
                        requests.append((a, hits[-1]))
            masks = [
                (sum(1 << (i - 7) for i in range(a, b + 1)), 2) for a, b in requests
            ]
            score = [sum(w for p, w in masks if m & p) for m in range(512)]
            fees = []
            for k in range(10):
                best = max(v for m, v in enumerate(score) if m.bit_count() == k)
                keys = [
                    m for m, v in enumerate(score) if m.bit_count() == k and v == best
                ]
                fees.append([best, len(keys), keys[0]])
                if z == 0:
                    n = 8 + (h == 32)
                    used = min(n, k)
                    q, r = divmod(n - used, used + 1)
                    assert best == n * (n + 1) - (used + 1) * q * (q + 1) - 2 * r * (
                        q + 1
                    )
            marg = []
            for d in range(9):
                init = score[1 << d]
                # Value on the original schedule whose only free date
                # is its first missing read b.
                forced = sum(
                    2
                    for a in range(7, 16)
                    for b in range(a, 16)
                    if forecast(a, b, b)[z] > h
                    and a <= 7 + d <= b
                    and forecast(a, b, 7 + d)[z] <= h
                )
                for m in range(512):
                    if m >> d & 1:
                        continue
                    l = max([6] + [7 + i for i in range(d) if m >> i & 1])
                    r = min([16] + [7 + i for i in range(d + 1, 9) if m >> i & 1])
                    assert score[m | 1 << d] - score[m] == sum(
                        2 for a, t in requests if l < a <= 7 + d <= t < r
                    )
                marg.append([7 + d, init, forced])
            rows.append([z, h, fees, marg])
    return rows


def local():
    # The interval opens just after mixed call one and closes just
    # before call three. At entry and exit, we charge every applicable cut.
    rows = []
    for policy in range(3):
        work = physical(*graph(1), policy)
        for side, L in enumerate((work[0], work[-1])):
            left = [union(t for t in L if t & ~x) for x in range(4096)]
            lower = table(L)[0]
            options = []
            for path in permutations(range(3)):
                P = [0]
                for c in path:
                    P.append(P[-1] | 1 << c)

                def trial(r, left=left, P=P, L=L, path=path):
                    def cost(x, y, k):
                        return (y & (left[x] | INC[7 - P[k]])).bit_count() + r * (
                            0 < k < 3
                        )

                    @cache
                    def best(x, k):
                        if x == 4095 and k == 3:
                            return 0, ()

                        def ways():
                            for t in sorted(set(L)):
                                if t & ~x:
                                    yield t, k
                            if k < 3:
                                yield MASK[path[k]], k + 1

                        answer = None
                        for t, j in ways():
                            y = x | t
                            h, tail = best(y, j)
                            opt = max(cost(x, y, j), h), ((t, j),) + tail
                            if answer is None or opt < answer:
                                answer = opt
                        return answer

                    h, order = best(0, 0)
                    best.cache_clear()
                    values = []
                    visit = []
                    x = 0
                    k = 0
                    for t, j in order:
                        if k != j:
                            assert j == k + 1 and t == MASK[path[k]]
                        values.append(t)
                        visit.append(j)
                        drain = [u for u in L if u & ~x and not u & ~(x | t)]
                        if k == j:
                            drain.remove(t)
                        values.extend(drain)
                        visit.extend([j] * len(drain))
                        x |= t
                        k = j
                    assert sorted(values) == sorted((*L, *MASK))
                    assert (
                        max(
                            v + r * (0 < k < 3)
                            for v, k in zip(loads(values), [0, *visit], strict=True)
                        )
                        == h
                    )
                    return h

                profile = [lower[p] for p in P[1:-1]]
                simple = [(INC[p] & INC[7 - p]).bit_count() for p in P[1:-1]]
                options.append([path, simple, profile, trial(0), trial(2)])
            rows.append([policy, side, options])
    return rows
