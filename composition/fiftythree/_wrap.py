"""Exact seam transitions for the rotation calendars."""

from functools import cache
from itertools import combinations


def subsets(P, k=2):
    return [s for q in range(k + 1) for s in combinations(sorted(P), q)]


empty = ((), ())


def graph(A, B, P):
    """Build the four adjacent transitions, including all final expiries."""
    tags = (A, B)
    keys = tuple({h[2] for h in row} for row in tags)
    avail = [subsets(P - y) for y in keys]
    (root,) = {h[2] for row in tags for h in row if not h[1]}
    versions = [{h[2]: h for h in row} for row in tags]
    assert keys[0] | keys[1] == P and len(keys[0]) == len(keys[1]) == 11
    for i in range(2):
        for y in P - keys[i]:
            t = versions[1 - i][y]
            while t:
                assert t[2] not in keys[i] or t == versions[i][t[2]]
                t = t[0]

    @cache
    def step(i, j, u, spare, loss=()):
        before = keys[i] | set(u[0])
        after = keys[j] | set(spare)
        retained = before & after
        memo = versions[i] | dict(u[1])
        for x in loss:
            memo.pop(x, None)

        def valid(h):
            return not h or h[2] in retained and memo.get(h[2]) == h and valid(h[0])

        memo = {x: h for x, h in memo.items() if valid(h)}
        missed = 0
        for h in sorted(tags[j], key=lambda t: len(str(t))):
            a, x, y, _m = h
            assert not x or memo[x] == a
            if y not in retained:
                memo[y] = h
            if memo.get(y) != h:
                missed += 1
                memo[y] = h
        return (
            (spare, tuple((x, memo[x]) for x in spare if x in memo)),
            len(after - before),
            missed,
        )

    # Enumerate every ideal of the optional keys for every occupied set.
    states = []
    for i in range(2):
        rows = []
        for S in avail[i]:
            for T in subsets(S):
                if all((x := versions[1 - i][y][1]) in keys[i] or x in T for y in T):
                    rows.append((S, tuple((y, versions[1 - i][y]) for y in T)))
        states.append(rows)
    check = {}
    for i, j in [(0, 1), (1, 0), (0, 0), (1, 1)]:
        row = {}
        base = len((keys[i] & keys[j]) - {h[2] for h in tags[i] & tags[j]})
        for u in states[i]:
            row[u] = []
            for s in avail[j]:
                v, d, m = step(i, j, u, s)
                assert v in states[j]
                if i != j:
                    assert v == step(i, j, empty, s)[0]
                    assert d == len(P - keys[i]) - len(u[0]) and m == base + len(
                        u[0]
                    ) - len(u[1])
                else:
                    assert not m and d == len(set(s) - set(u[0]))
                row[u].append((v, d, m))
        check[i, j] = row
    losses = subsets(P, 3)
    for u in states[0]:
        for s in avail[0]:
            v, d, _ = step(0, 0, u, s)
            assert step(0, 0, u, s, (root,)) == ((s, ()), d, 11)
            for x in losses:
                w, l, m = step(0, 0, u, s, x)
                assert w[0] == s and set(w[1]) <= set(v[1]) and w in states[0]
                assert l == d and m <= 11
    step.cache_clear()
    return check, len(losses) * len(states[0]) * len(avail[0])


def finish(check, pattern, prices, rent, cap=2):
    # The first switch has a separable charge checked on every state in graph().
    dp = {empty: 0}
    assert pattern[0:2] == (0, 1) and not pattern[-1]
    for i, j, p in zip(pattern, pattern[1:] + (0,), prices, strict=True):
        nxt = {}
        for u, c in dp.items():
            for v, d, m in check[i, j][u]:
                if len(v[0]) > cap:
                    continue
                z = c + d * p + m + rent * len(v[0])
                if v not in nxt or z < nxt[v]:
                    nxt[v] = z
        dp = nxt
    assert set(dp) == {v for v in check[0, 0] if len(v[0]) <= cap}
    rows = {}
    for v, z in dp.items():
        key = len(v[0]), len(v[1])
        if key not in rows or z < rows[key]:
            rows[key] = z
    return tuple((t, u, z) for (t, u), z in sorted(rows.items()))


def transfer(rows, p):
    # p is the first price of the next block. Terminal uses no incoming offset.
    result = {}
    for t, u, z in rows:
        a = z if p is None else z - p * t + t - u
        key = 0 if p is None else u
        if key not in result or a < result[key]:
            result[key] = a
    return tuple(sorted(result.items()))


def seam(pattern, prices, rent, q):
    # Last switch back to A, with rent on the return itself.
    k = max(i for i, x in enumerate(pattern) if x)
    valid = (8 - k) * rent - q
    alt = min([0] + [prices[j] + (8 - j) * rent + 1 - q for j in range(k + 1, 8)])
    return min(valid, alt), alt - valid


def check_costs(rows, pattern, prices, rent, q, cap=2):
    G = transfer(rows, q)
    C = min(a for u, a in G)
    h, r = seam(pattern, prices, rent, q)
    assert C == min(z for t, u, z in rows) + cap * h
    assert min(u for u, a in G if a == C) == cap * int(r > 0)
    if r > 0:
        assert all(a - C >= (cap - u) * min(1, r) for u, a in G)
        if r <= 1:
            assert all(a - C == (cap - u) * r for u, a in G)
    return G
