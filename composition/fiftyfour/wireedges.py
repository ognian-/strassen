"""Independent enumeration of labelled supports for the recorded wire at b=1."""

from collections import Counter
from functools import reduce
from itertools import combinations, pairwise, product
from math import prod
from operator import and_, or_

from ..twelve.digits import modular_rank


def evaluations(shape):
    words = list(product(*(range(d) for d in shape)))
    V = [
        [1] + [int(w[i] == v) for i, d in enumerate(shape) for v in range(1, d)]
        for w in words
    ]
    ranks = [
        modular_rank((a for j, a in enumerate(V) if S >> j & 1), 7)
        for S in range(1 << len(V))
    ]
    return words, ranks


def subsets(S):
    A = S
    while A:
        yield A
        A = (A - 1) & S
    yield 0


def colourings(ground, r, s):
    independent = [a.bit_count() == v for a, v in enumerate(r)]

    def step(rem, k):
        if k == 1:
            if independent[rem]:
                yield (rem,)
            return
        if rem.bit_count() > k * r[rem]:
            return
        for A in subsets(rem):
            if independent[A]:
                for tail in step(rem ^ A, k - 1):
                    yield (A, *tail)

    yield from step(ground, s)


def lists(words, r):
    n = len(words)
    E = (1 << n) - 1
    two = list(colourings(E, r, 2))
    ans = Counter()
    for P in range(E + 1):
        for both in subsets(P):
            Q = (E ^ P) | both
            ok = any((a & P) == a and (b & Q) == b for a, b in two)
            assert ok == all(u.bit_count() <= r[u & P] + r[u & Q] for u in range(E + 1))
            if ok:
                ans[both.bit_count()] += 1
    assert (
        sum(
            2**t * comb_n
            for t, comb_n in Counter(i.bit_count() for i in range(E + 1)).items()
        )
        == 3**n
    )
    result = {"tested": 3**n, "accepted": sorted(ans.items())}
    if n == 6:
        pairs = []
        for i, j in combinations(range(n), 2):
            force = (1 << i) | (1 << j)
            price = min((b | force).bit_count() for a, b in two)
            # Charge for every entry, including externally forced duplicates.
            bill, A, B = min(
                (a.bit_count() + 2 * (b | force).bit_count(), a, b | force)
                for a, b in two
            )
            assert bill == 6 + price
            if price > 2:
                pairs.append([words[i], words[j], price, A, B])
        assert all(u[1] == v[1] for u, v, *_ in pairs) and len(pairs) == 3
        result["costly_pairs"] = pairs
    return result


def verify(shapes, s):
    n = sum(map(prod, shapes))
    all_entries = (1 << (n * s)) - 1
    one = [sum(1 << (s * e + i) for e in range(n)) for i in range(s)]
    counts = Counter({(0,) * s: 1})
    supports = {(0,) * s: 0}
    D = [0] * (s + 1)
    J = [0] * (s + 1)
    offset = 0
    for shape in shapes:
        W, r = evaluations(shape)
        E = (1 << len(W)) - 1
        for k in range(s + 1):
            values = [a.bit_count() - k * v for a, v in enumerate(r)]
            d = max(values)
            D[k] += d
            J[k] |= reduce(and_, (a for a, y in enumerate(values) if y == d)) << offset
        local = Counter()
        used = Counter()
        for row in colourings(E, r, s):
            loads = tuple(a.bit_count() for a in row)
            local[loads] += 1
            used[loads] |= sum(
                1 << (s * (e + offset) + i)
                for i, a in enumerate(row)
                for e in range(len(W))
                if a >> e & 1
            )
        total = Counter()
        touched = Counter()
        for a, b in product(counts, local):
            c = tuple(x + y for x, y in zip(a, b))
            total[c] += counts[a] * local[b]
            touched[c] |= supports[a] | used[b]
        counts, supports = total, touched
        offset += len(W)
    assert D[s] == 0 and J[s] == 0 and J[0] == (1 << n) - 1
    loads = tuple(x - y for x, y in pairwise(D))
    assert loads in counts
    p = [next(k for k, A in enumerate(J) if not A >> e & 1) for e in range(n)]
    expected = sum(1 << (s * e + i) for e, m in enumerate(p) for i in range(m))
    assert supports[loads] == expected
    for prices in (range(1, s + 1), [2**i for i in range(s)]):
        costs = {row: sum(a * b for a, b in zip(prices, row)) for row in counts}
        assert [row for row, c in costs.items() if c == min(costs.values())] == [loads]
        for e, i in product(range(n), range(s)):
            charge = min(
                c for row, c in costs.items() if supports[row] >> (s * e + i) & 1
            )
            assert charge - costs[loads] == max(0, prices[i] - prices[p[e] - 1])
    # Each equality at a cut disallows its unbudgeted labels outside the least ideal.
    tests = []
    for A in range(1 << s):
        k = A.bit_count()
        other = [i for i in range(s) if not A >> i & 1]
        bad = sum(
            1 << (s * e + i) for i in other for e in range(n) if not J[k] >> e & 1
        )
        tests.append((D[k], other, bad))
    valid = active = 0
    for caps in product(range(n + 1), repeat=s):
        seen = with_duplicates = 0
        for row, edges in supports.items():
            if all(x <= y for x, y in zip(row, caps)):
                seen |= edges
                with_duplicates |= edges | reduce(
                    or_, (one[i] for i in range(s) if caps[i] > row[i]), 0
                )
        allowed = all_entries
        for d, other, bad in tests:
            slack = sum(caps[i] for i in other) - d
            if slack < 0:
                allowed = 0
                break
            if not slack:
                allowed &= ~bad
        assert seen == with_duplicates == allowed
        valid += int(bool(allowed))
        active += allowed.bit_count()
    return {
        "blocks": shapes,
        "labels": s,
        "deficits": D,
        "loads": loads,
        "last": p,
        "caps": (n + 1) ** s,
        "feasible_caps": valid,
        "possible_entries": active,
        "tests": n * s * (n + 1) ** s,
        "colourings": sum(counts.values()),
        "optimal": counts[loads],
    }


def run(times, inputs):
    binary = [(2, 3), (3, 3), (2, 2, 2)]
    profiles = [verify([shape], 2) for shape in binary] + [
        verify([(2, 3)], 3),
        verify([(2, 2, 3)], 3),
        verify([(2, 2, 3), (2, 2, 1), (1, 1, 1)], 3),
    ]
    return {"lists": [lists(*evaluations(g)) for g in binary], "profiles": profiles}
