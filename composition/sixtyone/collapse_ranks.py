"""LXI. Independent incidence and weighted-quotient calculations on the moving divisor."""

from collections import Counter
from functools import cache
from itertools import combinations, combinations_with_replacement
from math import comb, factorial, gcd, prod


def orders(m, n):
    for row in combinations_with_replacement(range(1, m), n):
        yield row, factorial(n) // prod(factorial(i) for i in Counter(row).values())


def catalan(n):
    return comb(2 * n, n) // (n + 1)


def quotient(m, j):
    if 2 * j > 6:
        return 0, 0, 0, []
    rank = hodge = rational = 0
    data = []
    units = [u for u in range(1, m + 1) if gcd(u, m) == 1]
    for row, _ in orders(m, j):
        if (2 * sum(row) - j * m) % (2 * m):
            continue
        mult = comb(6, 2 * j) * factorial(2 * j)
        for n in Counter(row).values():
            mult = mult // factorial(2 * n) * catalan(n)
        levels = sorted(
            {(2 * sum(u * r % m for r in row) - j * m) // (2 * m) for u in units}
        )
        rank += mult
        hodge += mult * (2 * sum(row) == j * m)
        rational += mult * (levels == [0])
        data.append([row, mult, levels])
    return rank, hodge, rational, data


def modular_rank(rows, p=101):
    base = {}
    for raw in rows:
        a = list(raw)
        for k in range(len(a)):
            q = a[k] % p
            if not q:
                continue
            if k not in base:
                inv = pow(q, -1, p)
                base[k] = [x * inv % p for x in a]
                break
            a = [(x - q * y) % p for x, y in zip(a, base[k])]
    return len(base)


@cache
def eliminated(width, columns, budget):
    if budget < 0:
        return 0
    return modular_rank(
        [int(all(i not in col for i in subset)) for col in columns]
        for n in range(min(width, budget) + 1)
        for subset in combinations(range(width), n)
    )


def interpolation(m):
    # Sort only the six omittable coordinates. Keep x_0 and x_1 separate.
    slots, survives, removed = [Counter() for _ in range(3)]
    inspected = 0
    for a in range(7):
        for colors, permutations in orders(m, a):
            mult = permutations * comb(6, a)
            for x1 in range(1, m + 1):
                x0 = -(sum(colors) + x1) % m or m
                labels = (x0, x1) + colors + (m,) * (6 - a)
                conj = tuple((-r % m or m) for r in labels)
                for j in range(a + 1):
                    buckets = {}
                    for J in combinations(range(a), j):
                        slots[j] += mult
                        power = 2 * sum(colors[i] for i in J) - m * j
                        if power % (2 * m):
                            continue
                        buckets.setdefault(power // (2 * m), []).append(J)
                    for power, columns in buckets.items():
                        inspected += 1
                        survives[j] += mult * len(columns)
                        cost = max(
                            7 + 2 * power - sum(labels) // m,
                            7 - 2 * power - sum(conj) // m,
                        )
                        removed[j] += mult * eliminated(a, tuple(columns), cost)
    return {
        "blocks": inspected,
        "slots": [slots[j] for j in range(7)],
        "invariant": [survives[j] for j in range(7)],
        "residual": [survives[j] - removed[j] for j in range(7)],
    }


def matchings(row):
    if not row:
        yield ()
    for k in range(1, len(row), 2):
        for a in matchings(row[1:k]):
            for b in matchings(row[k + 1 :]):
                yield ((row[0], row[k]),) + a + b


def coefficient(matching, omitted):
    return prod(int(a in omitted) - int(b in omitted) for a, b in matching)


def signed(matching, omitted, flips):
    sign = coefficient(matching, omitted)
    return sign * (-1) ** sum(a in flips or b in flips for a, b in matching)


def gram(matrix):
    columns = list(zip(*matrix))
    return [[sum(u * v for u, v in zip(a, b)) for a in columns] for b in columns]


def smith_two(raw):
    # Unit pivots over the rationals localized at 2; retain enough bits to see 8.
    p = 256
    a = [list(row) for row in raw]
    remaining = len(a[0])
    result = []
    for order in range(4):
        while remaining:
            pivot = next(
                ((i, j) for i, row in enumerate(a) for j, x in enumerate(row) if x & 1),
                None,
            )
            if pivot is None:
                break
            i, j = pivot
            row = a.pop(i)
            unit = pow(row.pop(j), -1, p)
            for k, v in enumerate(a):
                q = v.pop(j) * unit % p
                if q:
                    a[k] = [(x - y * q) % p for x, y in zip(v, row)]
            result.append(2**order)
            remaining -= 1
        if not remaining:
            return dict(sorted(Counter(result).items()))
        p //= 2
        a = [[x // 2 for x in row] for row in a]
    raise ArithmeticError("missing column pivot")


def matching_data(j):
    labels = range(6)
    columns = [
        p for selected in combinations(labels, 2 * j) for p in matchings(selected)
    ]
    W = []
    for omitted in combinations(labels, j):
        for n in range(7 - j):
            for flips in combinations([x for x in labels if x not in omitted], n):
                row = [signed(p, omitted, flips) for p in columns]
                # x1 doubles every reading.
                W.extend((row, row))
    G = gram(W)
    assert len(W) == comb(6, j) * 2 ** (7 - j)
    assert all(G[i][i] == 128 for i in range(len(columns)))
    for i, p in enumerate(columns):
        for k, q in enumerate(columns):
            if sorted(sum(p, ())) != sorted(sum(q, ())):
                assert G[i][k] == 0
                continue
            diag = sum(
                coefficient(p, J) * coefficient(q, J)
                for J in combinations(sorted(sum(p, ())), j)
            )
            assert G[i][k] == diag * 2 ** (7 - j)
    small = catalan(j)
    return {
        "j": j,
        "shape": [len(W), len(columns)],
        "elementary": smith_two(W),
        "gram_block": [row[:small] for row in G[:small]],
        "matchings": columns[:small],
        "odd_control": modular_rank(W),
    }


def chern(n, *degrees):
    d = n - len(degrees)
    a = [comb(n + 1, i) for i in range(d + 1)]
    for q in degrees:
        for i in range(1, d + 1):
            a[i] -= q * a[i - 1]
    return a[-1] * prod(degrees)


def branch_table(m):
    Y, Z, smooth = chern(5, 2 * m), chern(5, m, 2 * m), chern(7, m, 2 * m)
    branches = [comb(6, j) * m ** (7 - j) * (m - 1) ** j for j in range(7)]
    central = Y + m
    jump = central - smooth
    assert jump == sum(branches) + (m - 1) ** 2 * (Y - Z)
    assert sum(branches) == m * (2 * m - 1) ** 6
    support = [quotient(m, j) for j in range(7)]
    ranks = [v[0] for v in support]
    vanish = [mass - r for mass, r in zip(branches, ranks)]
    result = {
        "m": m,
        "Y": Y,
        "Z": Z,
        "smooth": smooth,
        "central": central,
        "jump": jump,
        "clusters": sum(branches),
        "remote": [comb(6, k) * m**k * (m - 1) ** (7 - k) for k in range(1, 7)],
        "masses": branches,
        "vanishing": vanish,
        "primitive": ranks,
        "hodge_33": [v[1] for v in support],
        "rational_hodge": [v[2] for v in support],
        "third": support[3][-1],
        "central_primitive": m * (Y - 5),
        "betti5": [6 - smooth - v for v in vanish],
    }
    if m <= 5:
        block = interpolation(m)
        assert block["residual"] == ranks and block["slots"] == branches
        result.update(interpolation=block)
    return result


def braid():
    vertices = range(128)
    edges = [(i, i ^ (1 << k)) for i in vertices for k in range(6) if not i >> k & 1]

    def delta(v):
        return [v[a] - v[b] for a, b in edges]

    def boundary(e):
        v = [0] * 128
        for t, (a, b) in zip(e, edges):
            v[a] += t
            v[b] -= t
        return v

    spectrum = Counter()
    for c in (0, 1):
        for mask in range(64):
            v = [(i >> 6 == c) * (-1) ** ((i & mask).bit_count()) for i in vertices]
            eigen = 2 * mask.bit_count()
            assert boundary(delta(v)) == [eigen * y for y in v]
            spectrum[eigen] += 1
    v = [(i < 64) * (-1) ** ((i & 3).bit_count()) for i in vertices]
    e = delta(v)
    w = [-t // 2 for t in e]
    assert [-t for t in boundary(w)] == [2 * t for t in v]

    def step(state, token):
        x, y = state
        s = 1 if token.islower() else -1
        if token.lower() == "x":
            return [a - s * b for a, b in zip(x, boundary(y))], y
        return x, [a + s * b for a, b in zip(y, delta(x))]

    def matrix(word):
        cols = []
        for start in ((v, [0] * 384), ([0] * 128, w)):
            x, y = start
            for token in reversed(word):
                x, y = step((x, y), token)
            u, r = x[0], -y[0]
            assert x == [u * t for t in v] and y == [r * t for t in w]
            cols.extend((u, r))
        a, c, b, d = cols
        assert a * d - b * c == 1
        return [a, b, c, d]

    words = ["x", "y", "xy", "yx", "xyXY"]
    answers = {
        suffix: [
            abs(2 - M[0] - M[3]) for M in (matrix("xy" + suffix), matrix("yx" + suffix))
        ]
        for suffix in ["", "x", "y", "X", "Y", "xy"]
    }
    return {
        "edges": len(edges),
        "eigen_on_nodes": dict(spectrum),
        "edge_squared": sum(y * y for y in w),
        "pairing": sum(a * b for a, b in zip(e, w)),
        "generators": {word: matrix(word) for word in words},
        "answers": answers,
    }


def panel():
    return {
        "branches": [branch_table(m) for m in (1, 2, 3, 4, 5, 6, 8, 12, 14)],
        "lattices": [matching_data(j) for j in range(4)],
        "braid": braid(),
    }
