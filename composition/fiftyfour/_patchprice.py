"""Count and minimize over all diagram assignments, by exact cardinality."""

from functools import cache


def pool(x, y):
    # A row gives total possibilities, best bill, its multiplicity
    # and one canonical labelled minimizer.
    if not x:
        return y
    if not y:
        return x
    a, b, c, d = x
    p, q, r, s = y
    if b < q:
        return a + p, b, c, d
    if q < b:
        return a + p, q, r, s
    return a + p, b, c + r, min(d, s)


def joint(x, y):
    a, b, c, d = x
    p, q, r, s = y
    return a * p, b + q, c * r, tuple(sorted(d + s))


def multiply(X, Y):
    z = [None] * (len(X) + len(Y) - 1)
    for i, x in enumerate(X):
        if x:
            for j, y in enumerate(Y):
                if y:
                    z[i + j] = pool(z[i + j], joint(x, y))
    return tuple(z)


def bits(T):
    while T:
        u = T & -T
        T -= u
        yield u.bit_length() - 1


def optimal(D, checks, costs):
    # Settle a direct local price only when its address is processed.
    # An empty subproblem has one empty solution.
    unit = (1, 0, 1, ())
    leaves = D.edges
    order = D.var

    @cache
    def support(j):
        if order[j] < 0:
            return 0
        mask = 1 << order[j]
        for x in leaves[j]:
            mask |= support(x)
        return mask

    @cache
    def rec(T, Q, P):
        if not T:
            assert not Q and not P
            return (unit,)
        # Disconnected sets of decisions can be multiplied.
        parts = [1 << i for i in bits(T)]
        for t in Q + P:
            x = support(t)
            assert x and not x & ~T
            if x.bit_count() < 2:
                continue
            updated = []
            for z in parts:
                if x & z:
                    x |= z
                else:
                    updated.append(z)
            parts = updated + [x]
        if len(parts) > 1:
            val = (unit,)
            for H in parts:
                val = multiply(
                    val,
                    rec(
                        H,
                        tuple(j for j in Q if support(j) & H),
                        tuple(j for j in P if support(j) & H),
                    ),
                )
            return val
        i = T.bit_length() - 1
        V = T ^ (1 << i)
        ans = [None] * (1 + T.bit_count())
        for u, k in enumerate([None, *D.options[i]]):
            q = {leaves[j][u] if order[j] == i else j for j in Q}
            if any(order[j] < 0 and leaves[j] for j in q):
                continue
            q = tuple(sorted(j for j in q if order[j] >= 0))
            p = [leaves[j][u] if order[j] == i else j for j in P]
            v = sum(leaves[j] for j in p if order[j] < 0)
            p = tuple(sorted(j for j in p if order[j] >= 0))
            if k is None:
                mult = (1, v, 1, ())
                off = 0
            else:
                bill, id_ = D.local[k]
                mult = D.count[k], v + bill, D.cheapest[k], (id_,)
                off = 1
            for b, row in enumerate(rec(V, q, p), off):
                if row:
                    ans[b] = pool(ans[b], joint(mult, row))
        return tuple(ans)

    if any(order[j] < 0 and leaves[j] for j in checks):
        return (None,) * (len(D.options) + 1), 0
    price = sum(leaves[j] for j in costs if order[j] < 0)
    out = rec(
        (1 << len(D.options)) - 1,
        tuple(sorted({j for j in checks if order[j] >= 0})),
        tuple(sorted(j for j in costs if order[j] >= 0)),
    )
    if price:
        out = tuple(joint((1, price, 1, ()), x) if x else None for x in out)
    n = rec.cache_info().currsize
    rec.cache_clear()
    support.cache_clear()
    return out, n
