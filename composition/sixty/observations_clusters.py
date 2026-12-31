"""Sharp one-mark interpolation via charges on congruence classes."""

from collections import Counter
from functools import cache
from itertools import combinations, pairwise, product

from ..fiftynine.ringshift import rise, solve, strip


def charge(t, Z, p, d=3):
    counts = Counter(x % 25 for x in Z)
    s = counts.pop(t % 25, 0)
    return 2 * s + sum(min(a, p - d + s) for a in counts.values())


@cache
def direct(t, zeros):
    xs = [x for i, x in zeros]
    assert len({x % 125 for x in [t, *xs]}) == len(xs) + 1
    assert max(Counter(x % 25 for x in xs).values(), default=0) <= 3
    costs = []
    for p in (4, 5, 6):
        bad = []
        count = 0
        for n in range(len(zeros) + 1):
            for U in combinations(zeros, n):
                q = charge(t, [x for i, x in U], p)
                test = solve(((t, 125), *((x, 0) for i, x in U)), p) < 0
                assert (q > 3) == test
                if test:
                    count += 1
                    m = 4 + sum(1 << i for i, x in U)
                    if not any(w & m == w for w in bad):
                        bad.append(m)
        costs.append((count, tuple(sorted(bad))))
    return costs


def run():
    types = {}
    local = set()
    for c in product(range(5), repeat=4):
        V = strip(c)
        stale = set()
        for i, j in combinations(range(20), 2):
            x, u = V[i]
            y, v = V[j]
            if (x - y) % 5 == 0 and (u - v) % 5:
                stale.add((1 << i) + (1 << j))
        assert V[2][1] == 125
        assert {V[j][1] % 5 for j in (2, 7, 12, 17)} == {0, 1, 2, 3}
        t = V[2][0]
        zeros = tuple(
            (i, x) for i, (x, y) in enumerate(V) if not y and (x - t) % 5 == 0
        )
        local.add((t, zeros))
        choices = direct(t, zeros)
        types[c] = [(tuple(sorted(stale)), q) for q in [(), *(x[1] for x in choices)]]
    Q = list(zip(*types.values(), strict=True))
    delta = []
    for A, B in pairwise(Q):
        a, b, u = map(Counter, (A, B, zip(A, B, strict=True)))

        def pairs(x):
            return sum(k * (k - 1) // 2 for k in x.values())

        delta.append([len(a), len(b), len(u), pairs(a) - pairs(u), pairs(b) - pairs(u)])
    C = (1, 0, 2, 0)
    D = (2, 0, 2, 0)
    A, B = types[C], types[D]
    assert [a == b for a, b in zip(A, B, strict=True)] == [True, False, True, True]
    assert set(A[1][1]) < set(B[1][1])
    return {
        "local": [[t, Z, [k for k, _ in direct(t, Z)]] for t, Z in sorted(local)],
        "transitions": delta,
        "pair": [C, D, [list(rise(m)) for m in sorted(set(B[1][1]) - set(A[1][1]))]],
    }
