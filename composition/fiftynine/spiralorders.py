"""A restricted menu hint and the only candidate at second harmonic through 16,384."""

from fractions import Fraction as Q
from itertools import combinations, pairwise
from time import process_time

from ..fiftyseven.rightsets import read


def plans():
    old = read("previeworder", 58)
    fees = [Q(q[0]) for q in old["fees"]]
    menus = old["menus"]

    def units(x):
        def step(charts):
            return min(a + b * x for _, a, b, r in charts)

        return tuple(step(c) - step(a) - step(b) for a, b, c in menus)

    delta = {x: units(x) for x in fees}
    assert [str(sum(delta[x])) for x in fees] == [row[-1] for row in old["fees"]]
    assert all(v >= 0 for r in delta.values() for v in r)
    for x, y in pairwise(fees):
        for i, j in combinations(range(4), 2):
            a = delta[x][i] - delta[x][j]
            b = delta[y][i] - delta[y][j]
            if a * b < 0:
                t = x + (y - x) * a / (a - b)
                delta[t] = units(t)
    keys = sorted(delta)

    def score(B, t):
        return sum((q for j, q in enumerate(delta[t]) if j not in B), start=Q(0))

    def solve(h):
        banks = list(combinations(range(4), h))
        opt = {t: min(score(B, t) for B in banks) for t in keys}

        def loss(B, w):
            return max((score(B, t) - w * opt[t], t) for t in keys)

        def pair(w):
            (x, t), B = min((loss(B, w), B) for B in banks)
            return [B, str(x), str(t)]

        at = max((v, t) for t, v in opt.items())
        early = min(banks, key=lambda B: score(B, Q(201, 4)))
        return [
            h,
            list(map(str, at)),
            pair(0),
            pair(1),
            early,
            list(map(str, loss(early, 1))),
        ]

    return {
        "size": len(keys),
        "cases": [solve(i) for i in range(5)],
        "peak": [str(x) for x in delta[Q(201, 4)]],
    }


def exception():
    k = 60
    u = v = 0
    d = []
    for i in range(k):
        a = k - 4 * u - 7 * v
        c = (a + 1) // 4
        d.append(a - 4 * c)
        u, v = v, c
    assert u == v == 0 and set(d) <= {0, -1, 1} and d == d[::-1]
    free = d.count(0)
    x = [int(q == 1) for q in d]
    y = [int(q != -1) for q in d]

    def power(x, n):
        # z=(1+i sqrt(15))/4, all variables stored as 1/2^(2 n k) times integers.
        p, q = 1, 0
        s = 4 ** (n * k)
        series = []
        for i in range(n * k + 1):
            if i % n == 0:
                series.append((p * 4 ** (n * k - i), q * 4 ** (n * k - i)))
            p, q = p - 15 * q, p + q
        r, t = zip(*(series[j + 1 - a] for j, a in enumerate(x)), strict=True)
        a, b = sum(r) - k * s, sum(t)
        c, e = s - series[-1][0], -series[-1][1]
        return a * a + 15 * b * b + c * c + 15 * e * e, 2 * (b * c - a * e)

    assert power(x, 2) == power(y, 2)
    if free:
        assert power(x, 1) != power(y, 1)
    return {
        "digits": d,
        "zeros": free,
        "ordered": 2**free,
        "self": 2 ** (free // 2),
        "example": [sum(t << j for j, t in enumerate(z)) for z in (x, y)],
    }


def run(times, inputs):
    begin = process_time()
    z = plans()
    times["deadline"] = process_time() - begin
    return {"hint": z, "survivor": exception(), "movements": movement()}


def movement():
    from ..fiftyfive.turnboard import bits, board, certificates, mask

    L, G = board()
    names = certificates()["one"]
    assert all(len({names[v] for v in q}) == len(q) for q in L)
    sites = sorted(
        (mask(v for v, n in enumerate(names) if G[v] and n == u).bit_count(), u)
        for u in range(42)
    )
    group = [mask(v for v, n in enumerate(names) if G[v] and n == u) for u in range(42)]
    assert sum(v.bit_count() for v in group) == 609

    def audit(k):
        visited = 0

        def extensions(x, picked, need, room):
            if not need:
                yield picked
                return
            for i in range(x, len(sites) - need + 1):
                size, n = sites[i]
                if need * size > room:
                    break
                yield from extensions(i + 1, (*picked, n), need - 1, room - size)

        def search(rem, M, limit):
            nonlocal visited
            if visited == 600:
                return ["cap", rem, M.bit_count()]
            visited += 1
            r = limit - M.bit_count()
            winner = None
            for v in bits(M):
                a = G[v] & ~M
                options = [
                    a & g for j, g in enumerate(group) if j != names[v] and j not in rem
                ]
                if 0 in options:
                    continue
                allowed = sorted(
                    {x for x in options if x.bit_count() <= r},
                    key=lambda j: (j.bit_count(), j),
                )
                if not allowed:
                    return None
                if winner is None or len(allowed) < len(winner):
                    winner = allowed
            if winner is None:
                return ["relaxed", rem, list(bits(M))]
            for q in winner:
                ok = search(rem, M | q, limit)
                if ok:
                    return ok

        start = sum(x for x, _ in sites[:k])
        for limit in range(start, 610):
            for rem in extensions(0, (), k, limit):
                answer = search(rem, sum(group[u] for u in rem), limit)
                if answer:
                    return [42 - k, start, limit, visited, answer]
        raise AssertionError

    return [audit(k) for k in range(1, 5)]
