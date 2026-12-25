"""Rooted binary charts. Every unordered split has a unique first child."""

from functools import cache


@cache
def parts(s):
    first = s & -s
    a = s
    pairs = []
    while a:
        if a != s and a & first:
            pairs.append((a, s - a))
        a = (a - 1) & s
    return tuple(sorted(pairs))


def nodes(t):
    if isinstance(t, int):
        return [t]
    a, b = nodes(t[0]), nodes(t[1])
    return a + b + [a[-1] | b[-1]]


def shape(S, size):
    if not parts(S):
        return S
    a, b = min(
        parts(S),
        key=lambda t: (max(size[i] for i in t), abs(size[t[0]] - size[t[1]]), t),
    )
    return (shape(a, size), shape(b, size))


def left(s):
    if not parts(s):
        return s
    h = 1 << (s.bit_length() - 1)
    return (left(s - h), h)


def greedy(s, width):
    """Eliminate by minimum output width. Charge the exposed values once."""
    pool = [1 << i for i in range(s.bit_length()) if s >> i & 1]
    sub = {x: x for x in pool}
    while len(pool) > 1:
        _, a, b = min(
            (width[a | b], a, b) for i, a in enumerate(pool) for b in pool[:i]
        )
        if (b & -b) < (a & -a):
            a, b = b, a
        pool = sorted([x for x in pool if x not in (a, b)] + [a | b])
        sub[a | b] = (sub[a], sub[b])
    return sub[s]


def optimum(S, w):
    """Count all optima, including children allowed to miss their own optimum."""

    @cache
    def best(s):
        return max(
            w[s] if s != S else 0,
            min((max(best(a), best(b)) for a, b in parts(s)), default=0),
        )

    cap = best(S)

    @cache
    def count(s):
        if s != S and w[s] > cap:
            return 0
        if not parts(s):
            return 1
        return sum(count(a) * count(b) for a, b in parts(s))

    def unrank(s, j):
        assert 0 <= j < count(s)
        if not parts(s):
            return s
        for a, b in parts(s):
            ways = count(a) * count(b)
            if j < ways:
                x, y = divmod(j, count(b))
                return (unrank(a, x), unrank(b, y))
            j -= ways
        raise AssertionError

    def rank(s, tree):
        if not parts(s):
            assert s == tree
            return 0
        a, b = (nodes(t)[-1] for t in tree)
        assert (a, b) in parts(s)
        start = sum(count(x) * count(y) for x, y in parts(s) if (x, y) < (a, b))
        return start + rank(a, tree[0]) * count(b) + rank(b, tree[1])

    c = count(S)
    tree = unrank(S, 0)
    for t in [0, c // 2, c - 1]:
        assert rank(S, unrank(S, t)) == t
    assert max([w[x] for x in nodes(tree)[:-1]], default=0) == cap
    return cap, c, tree
