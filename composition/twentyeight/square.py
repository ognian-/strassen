from collections import Counter
from functools import cache
from itertools import combinations, permutations, product

from ..twentysix.square import balanced, columns, viable
from .common import get


def matching(c):
    adj = [
        sum(
            1 << j
            for j, w in enumerate(c)
            if j != i and viable(v, w) and not (balanced(v) and balanced(w))
        )
        for i, v in enumerate(c)
    ]

    @cache
    def best(m):
        if not m:
            return 0
        i = (m & -m).bit_length() - 1
        x = adj[i] & m
        t = m ^ (1 << i)
        ans = best(t)
        while x:
            ans = max(ans, 1 + best(t ^ (x & -x)))
            x ^= x & -x
        return ans

    return best((1 << 14) - 1)


def cube():
    vs = list(product(range(2), repeat=3))[1:]
    ds = list(product(range(-3, 4), repeat=3))

    def h(d, v):
        return sum(a * b for a, b in zip(d, v))

    zeros = {tuple(int(h(d, v) != 0) for v in vs) for d in ds} - {(0,) * 7}
    deleted = {tuple(int(h(d, v) == b) for v in vs) for d in ds for b in [1, 2, 3]}
    cuts = {
        tuple(2 * i + int(j) * (1 - 2 * i) for i, j in zip(u, v))
        for u in deleted
        for v in zeros
    }
    result = []
    for a in range(1, 4):
        w = [
            r
            for r in product(range(3), repeat=7)
            if sum(r) < 3 * a and all(h(d, r) <= 2 * (sum(r) - a) for d in cuts)
        ]
        result.append(w)
    assert result[:2] == [[], []] and len(result[-1]) == 4
    for v in result[-1]:
        assert sorted(v) == [1] * 6 + [2] and sum(vs[v.index(2)]) in (1, 3)
    return dict(cuts=len(cuts), exceptions=result)


def run(times, inputs):
    z = get("square")
    assert z["interval"] == [44, 56] and z["identities"] == 13
    out = []
    for k in (3, 4):
        d = Counter()
        for a in combinations(range(1, 8), k - 1):
            for b in permutations(range(1, 8), k - 1):
                d[matching(list(columns((0, *a), (0, *b))))] += 1
        out.append(d)
    assert max(out[-1]) == 3 and sum(out[-1].values()) == 7350
    return dict(control=z["interval"], cube=cube(), partners=out)
