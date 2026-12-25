"""Generate all traces from subtrees, in the reverse direction to the prescribed-path recursion."""

from collections import Counter
from functools import cache
from itertools import combinations, product

from ..fiftythree.marksprice import menus
from .common import old, past


def build():
    code = past(45, "jets")
    marks = tuple(code["added"])
    raw = Counter(x for t in past(34, "optics")["jets"] for x in t)
    support = frozenset(raw) | set(marks)
    truth = {x: sum((x & t) == t for t in code["code"]) % 2 for x in support}
    assert truth[marks[0]] == truth[marks[1]] == 0
    positive = sorted(x for x in raw if truth[x])
    shared = [i for i in range(9) if not ((marks[0] ^ marks[1]) >> i & 1)]
    hits = [
        v
        for n in range(4)
        for v in combinations(shared, n)
        if all(any(((x ^ marks[0]) >> j) & 1 for j in v) for x in positive)
    ]
    assert hits == [(4, 5, 6)]

    @cache
    def sub(G, n):
        assert all((x in G) == (q != -1) for x, q in zip(marks, n))
        W = sum(raw[x] for x in G)
        V = {}
        if len({truth[x] for x in G}) == 1:
            V[tuple((9,) * max(0, m) for m in n)] = (max(*n, 0) * W, 1)
            if max(n) < 1:
                return V
        if 0 in n:
            return V
        for j in range(9):
            A = frozenset(x for x in G if x >> j & 1)
            if not A or A == G:
                continue
            L, R = (
                sub(K, tuple(m - 1 if x in K else -1 for m, x in zip(n, marks)))
                for K in (A, G - A)
            )
            for (p, (a, r)), (q, (b, s)) in product(L.items(), R.items()):
                T = tuple((j,) + h + i if m >= 0 else () for m, h, i in zip(n, p, q))
                f = W + a + b
                best, count = V.get(T, (10**9, 0))
                if f <= best:
                    V[T] = f, r * s + (count if f == best else 0)
        return V

    def inspect(G, tree):
        j, A, B = tree
        if j == 9:
            assert len({truth[x] for x in G}) == 1
            assert not A or marks[0] in G
            assert not B or marks[1] in G
            return {x: (9,) * max(A, B) for x in G}
        S = {x for x in G if x >> j & 1}
        assert S and S != G
        V = {**inspect(S, A), **inspect(G - S, B)}
        return {x: (j,) + p for x, p in V.items()}

    result = []
    for source, W in menus():
        V = sub(support, tuple(map(len, source)))
        J = []
        for u, v, fee, tree in W:
            probe = inspect(support, tree)
            paths = tuple(probe[x] for x in marks)
            assert paths == (tuple(u), tuple(v))
            assert fee == sum(len(probe[x]) * raw[x] for x in support)
            price, count = V.pop(paths)
            assert fee == price
            nodes = tree
            joint = []
            while True:
                k, C, D = nodes
                assert k < 9
                joint.append(k)
                if (marks[0] ^ marks[1]) >> k & 1:
                    break
                nodes = C if marks[0] >> k & 1 else D
            J.append([u, v, fee, count, joint])
        assert not V
        result.append([source, J])
    assert [z["initial"] for z in old("marksprice")] == [a for a, _ in result]
    return {
        "traces": result,
        "positive": positive,
        "first_common": hits,
        "subproblems": sub.cache_info().currsize,
        "sample": len(support),
        "weight": sum(raw.values()),
    }


def run(times, inputs):
    return build()
