"""Spatial and label restrictions on five rays and two adjacent rings."""

from itertools import product
from math import prod

from sympy import Matrix

from ..liv_pilot.branches import reduce_rows
from ..liv_pilot.shells import index

SITES = ((1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1))
SLOPES = (-3, -1, 0, 1, 3)


def valuation(x):
    assert x
    t = 0
    while x % 5 == 0:
        t += 1
        x //= 5
    return t


def fit(nodes, values, n):
    # Newton order choosing a least-valued next product on remaining points.
    mod = 5**n
    current = list(values)
    remaining = list(range(len(nodes)))
    base = [1] * len(nodes)
    size = 0
    for _ in range(len(nodes)):
        i = min(remaining, key=lambda j: valuation(base[j]))
        remaining.remove(i)
        k = min(n, valuation(base[i]))
        g = 5**k
        size += n - k
        if current[i] % g:
            return False, None
        if k < n:
            z = current[i] // g * pow(base[i] // g, -1, mod // g) % (mod // g)
        else:
            z = 0
        for j in remaining:
            current[j] = (current[j] - z * base[j]) % mod
            base[j] *= nodes[j] - nodes[i]
    return True, size


def restrictions(sites, n, cut, exponents):
    nodes = []
    values = []
    for r, i in sites:
        x, y = (r * u for u in SITES[i])
        v = index(x, y)
        assert v == 1 + 4 * r * r + SLOPES[i] * r
        nodes.append(v + 8 * r * (i < cut))
        values.append(x ** exponents[0] * y ** exponents[1])
    N = len(sites)
    full = 2**N - 1
    minimal = []
    good = []

    def select(a, s):
        return [v for i, v in enumerate(a) if (s >> i) & 1]

    def length(s):
        return fit(select(nodes, s), [0] * s.bit_count(), n)[1]

    for s in range(full + 1):
        possible = fit(select(nodes, s), select(values, s), n)[0]
        good.append(int(possible))
        if not possible and all(good[s ^ (1 << i)] for i in range(N) if s >> i & 1):
            minimal.append(s)
    assert all(
        good[s] == (not any(s & u == u for u in minimal)) for s in range(full + 1)
    )
    # Coefficients of the failure indicator as a multilinear function.
    terms = [1 - x for x in good]
    for i in range(N):
        for s in range(full + 1):
            if s >> i & 1:
                terms[s] -= terms[s ^ (1 << i)]
    counts = []
    for k in range(1, N + 1):
        count = 0

        # Disjoint labelled classes. Polynomials can be chosen independently.
        def extend(s, r):
            if r == 1:
                return int(good[s] and s != 0)
            if s.bit_count() < r:
                return 0
            x = s
            acc = 0
            while x:
                if good[x]:
                    acc += extend(s ^ x, r - 1)
                x = (x - 1) & s
            return acc

        count = extend(full, k)
        if count:
            counts = [k, count]
            break
    certificates = []
    for s in minimal:
        x = select(nodes, s)
        y = select(values, s)
        denominators = [prod(u - v for v in x if u != v) for u in x]
        m = max(n, max(map(valuation, denominators)))
        weights = []
        for d in denominators:
            t = valuation(d)
            weights.append(5 ** (m - t) * pow(d // 5**t, -1, 5**n) % 5**n)
        assert all(weights)
        assert all(
            sum(a * b**k for a, b in zip(weights, x, strict=True)) % 5**n == 0
            for k in range(len(x))
        )
        v = sum(a * b for a, b in zip(weights, y, strict=True)) % 5**n
        assert v
        certificates.append([s, weights, v])
    total = length(full)
    return {
        "cut": cut,
        "nodes": nodes,
        "values": values,
        "length": total,
        "power": n,
        "conductor": [n - total + length(full ^ (1 << i)) for i in range(N)],
        "minimal": minimal,
        "decisions": certificates,
        "source_loss": [i for i in range(N) if good[full ^ (1 << i)]],
        "feasible": sum(good),
        "partitions": counts,
        "failure": [[s, x] for s, x in enumerate(terms) if x],
        "first": next((k for k in range(N + 1) if not good[(1 << k) - 1]), None),
    }


def flags(p, cut):
    slopes = [a + 8 * (i < cut) for i, a in enumerate(SLOPES)]

    def rank(rows):
        if p:
            return len(reduce_rows([tuple(x % p for x in r) for r in rows], p))
        return Matrix(rows).rank()

    n = len(slopes)
    names = ("spatial", "label", "sum", "intersection", "generated")
    data = {name: {"ranks": [], "conductor": [None] * n} for name in names}
    for t in range(n):
        tables = {name: [] for name in ("spatial", "label", "generated")}
        for i, j, k in product(range(t + 1), repeat=3):
            if i + j + k > t:
                continue
            row = [x**i * y**j * a**k for (x, y), a in zip(SITES, slopes, strict=True)]
            if k == 0:
                tables["spatial"].append(row)
            if i + j == 0:
                tables["label"].append(row)
            tables["generated"].append(row)
        tables["sum"] = tables["spatial"] + tables["label"]
        for name, rows in tables.items():
            r = rank(rows)
            d = data[name]
            d["ranks"].append(r)
            for i, v in enumerate(d["conductor"]):
                if v is None and rank(rows + [[int(j == i) for j in range(n)]]) == r:
                    d["conductor"][i] = t
        a, b, z, u, _ = (data[name] for name in names)
        u["ranks"].append(a["ranks"][t] + b["ranks"][t] - z["ranks"][t])
        u["conductor"] = [
            None if x is None or y is None else max(x, y)
            for x, y in zip(a["conductor"], b["conductor"], strict=True)
        ]
    for d in data.values():
        d["loss"] = [n * (i + 1) - sum(d["ranks"][: i + 1]) for i in range(n)]
    return {"field": p, "cut": cut, "spaces": data}


def adjacent(p, cut):
    # Germ of actual labels n at r+shift. Radius r is public.
    polynomials = []
    for h in (0, 1):
        for i, a in enumerate(SLOPES):
            b = a + 8 * (i < cut)
            x = (1 + 4 * h * h + b * h, 8 * h + b, 4)
            polynomials.append(tuple(t % p if p else t for t in x))

    def contact(x, y):
        return next((i for i in range(3) if x[i] != y[i]), None)

    merges = []
    for i, j in product(range(10), repeat=2):
        if i >= j:
            continue
        v = contact(polynomials[i], polynomials[j])
        if v is None:
            merges.append((i, j))
    # Work in the normalization of distinct germs only.
    unique = list(dict.fromkeys(polynomials))
    c = [sum(contact(x, y) for y in unique if x != y) for x in unique]
    return {
        "field": p,
        "cut": cut,
        "merges": merges,
        "distinct": len(unique),
        "conductor": c,
        "ten_labels": [
            None if polynomials.count(x) > 1 else c[unique.index(x)]
            for x in polynomials
        ],
        "loss": sum(c) // 2,
    }


def run(times, inputs):
    inner = [(5, i) for i in range(5)]
    double = inner + [(6, i) for i in range(5)]
    return {
        "axes": [
            restrictions([inner[i] for i in (0, 1, 3, 4)], 3, c, (2, 0))
            for c in range(5)
        ],
        "inner": [restrictions(inner, 4, c, (2, 1)) for c in range(5)],
        "adjacent": [restrictions(double, 4, c, (2, 1)) for c in range(5)],
        "flags": [flags(p, c) for p in (0, 5) for c in range(5)],
        "germs": [adjacent(p, c) for p in (0, 5) for c in range(5)],
    }
