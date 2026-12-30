"""Two-prime obstruction and verification of the signed incidence construction.

Verify the integer solution on the seven-row sharp example coefficient by
coefficient. On larger signed blocks, certify the row lattices after every
allowed norm deletion by unit pivots and signed cycle tests.
"""

from collections import Counter
from fractions import Fraction
from itertools import product

from sympy import Matrix


def value(ps, t):
    """Minimum over partitions using balanced parts, at most two lengths."""
    if not t:
        return 0
    assert len(ps) > 1
    costs = [sum(p + 1 for p in ps[: j + 1]) for j in range(len(ps))]
    j = min(range(1, len(ps)), key=lambda i: Fraction(costs[i], i))
    choices = []
    for n in {t // j, (t + j - 1) // j}:
        if n > 0 and n <= t <= n * (len(ps) - 1):
            k, r = divmod(t, n)
            choices.append((n - r) * costs[k] + (r * costs[k + 1] if r else 0))
    return min(choices)


def optimum(ps, ranks):
    s = sum(ranks)
    k = s - max(ranks)
    lo, hi = 0, s + 1
    while lo + 1 < hi:
        t = (lo + hi) // 2
        if value(ps, t) <= min(s + t, 2 * (k + t)):
            lo = t
        else:
            hi = t
    return 1 + s + lo


def partitions(ps, t):
    # Independent dynamic check. Do not assume a shape of the minimizer.
    costs = [0]
    for s in range(1, t + 1):
        costs.append(
            min(
                costs[s - j] + sum(x + 1 for x in ps[: j + 1])
                for j in range(1, min(s + 1, len(ps)))
            )
        )
    assert costs == [value(ps, s) for s in range(t + 1)]
    return costs


def path_lift():
    """Solve the integer group-ring system for labels on F2² × F3²."""
    ps = [2, 3]
    coords = list(product(range(2), range(2), range(3), range(3)))
    orders = [2, 2, 3, 3]

    def move(z, g):
        return tuple((a + b) % p for a, b, p in zip(z, g, orders))

    def translate(f, g):
        return Counter({move(z, g): n for z, n in f.items()})

    one = Counter({coords[0]: 1})
    rows = []
    for p in ps:
        offset = 0 if p == 2 else 2
        pair = range(offset, offset + 2)
        plane = Counter(
            {z: 1 for z in coords if all(z[i] == 0 for i in range(4) if i not in pair)}
        )
        total = Counter()
        for i in range(p + 1):
            g = [0] * 4
            g[offset : offset + 2] = [1, i] if i < p else [0, 1]
            norm = Counter({tuple(a * j % p for a in g): 1 for j in range(p)})
            if i == 0:
                norm.subtract(plane)
            total.update(norm)
            w = Counter({z: (1 if p == 3 else -1) * n for z, n in norm.items()})
            assert translate(w, g) == w
            rows.append((g, w))
        assert total == Counter({coords[0]: p})
    # For every test column e_j solve Hx=e_j−w. x_0=x_7=0.
    columns = []
    for j in range(len(rows)):
        x = Counter()
        col = []
        for i, (g, w) in enumerate(rows):
            old = x.copy()
            if i == j:
                x.update(one)
            x.subtract(w)
            diff = x.copy()
            diff.subtract(old)
            if i == j:
                diff.subtract(one)
            assert translate(diff, g) == diff
            if i + 1 < len(rows):
                col.append([x[z] for z in coords])
        assert x == Counter()
        columns.append(col)
    return {
        "order": len(coords),
        "input_entries": len(columns[0]),
        "defeated": len(rows),
        "legal_slots": [i % 2 for i in range(6)],
        "generators": [g for g, _ in rows],
        "checked_coefficients": len(coords) * len(rows) ** 2,
        "max_abs": max(abs(z) for c in columns for x in c for z in x),
    }


def edge(rows, p, l, a, b, sign=-1):
    assert a != b
    rows.append((p, l, {x: s for x, s in [(a, 1), (b, sign)] if x is not None}))


def cycle(ps, reverse=True):
    # Even cycle lengths, attached to one common vertex.
    rows = []
    for p in ps:
        assert p % 2 == 1
        vertices = ["v"] + [(p, i) for i in range(p)] + ["v"]
        for i in range(p + 1):
            edge(
                rows,
                p,
                i,
                vertices[i],
                vertices[i + 1],
                1 if reverse and i == 0 else -1,
            )
    return rows


def paths(blocks):
    assert len(blocks) in {1, 2}
    rows = []
    for j, ps in enumerate(blocks):
        assert ps[0] == 2
        for p in ps[int(len(blocks) == 2) :]:
            vertices = [None] + [(j, p, i) for i in range(p)] + [j]
            for i in range(p + 1):
                edge(rows, p, i, vertices[i], vertices[i + 1])
    if len(blocks) == 2:
        # Three arms. Exactly two different arms carry each binary line.
        for endpoints, (p, q) in zip([None, 0, 1], [(0, 1), (0, 2), (1, 2)]):
            edge(rows, 2, p, "v", ("w", p, q))
            edge(rows, 2, q, ("w", p, q), endpoints)
    return rows


def colors(rows):
    neighbors = {}
    for _, _, d in rows:
        for i in d:
            neighbors.setdefault(i, set()).update(set(d) - {i})
    red = set()
    blue = set()
    queue = [(next(iter(neighbors)), True)]
    while queue:
        v, c = queue.pop()
        own, opposite = (red, blue) if c else (blue, red)
        assert v not in opposite
        if v not in own:
            own.add(v)
            queue.extend((i, not c) for i in neighbors[v])
    assert len(red) + len(blue) == len(neighbors)
    return sorted([len(red), len(blue)])


def minor(rows):
    """Leaf elimination. A remaining unbalanced cycle contributes two."""
    a = list(rows)
    while True:
        counts = Counter(x for d in a for x in d)
        leaves = {x for x, n in counts.items() if n == 1}
        if not leaves:
            break
        a = [d for d in a if not leaves.intersection(d)]
    if not a:
        return 1
    variables = list(dict.fromkeys(x for d in a for x in d))
    assert len(variables) == len(a)
    return abs(int(Matrix([[d.get(i, 0) for i in variables] for d in a]).det()))


def lattice(rows):
    primes = sorted({p for p, _, _ in rows})
    full = Counter()
    for exceptional in [0, *primes]:
        # Zero here covers any other residue characteristic.
        choices = [[None] if p == exceptional else range(p + 1) for p in primes]
        for labels in product(*choices):
            off = dict(zip(primes, labels))
            left = [d for p, l, d in rows if off[p] != l]
            m = minor(left)
            assert m == 1 or (m == 2 and exceptional > 2)
            full[m] += 1
    return {
        "primes": primes,
        "slots": colors(rows),
        "rows": len(rows),
        "unit_minors": full[1],
        "absolute_two": full[2],
    }


def run():
    prime_sets = [
        [2, 3],
        [2, 3, 5],
        [2, 5, 11, 13],
        [3, 5, 7, 11, 13],
        [7, 11, 13, 17, 19, 23, 29],
    ]
    small = cycle([3, 5], False)
    failed = minor([d for p, l, d in small if not (p == 5 and l == 0)])
    assert failed == 0
    return {
        "plane_prices": [
            {"primes": p, "ranks": r, "options": optimum(p, r)}
            for p in [[2, 3], [2, 3, 5], [3, 5, 7]]
            for r in [[6], [1, 5], [2, 4], [3, 3], [5, 7], [5, 6], [1] * 11]
        ],
        "balanced": [
            {"primes": p, "at_100": partitions(p, 100)[-1]} for p in prime_sets
        ],
        "path": path_lift(),
        "incidence": [
            lattice(rows)
            for rows in [
                paths([[2, 3]]),
                paths([[2, 3, 5]]),
                paths([[2, 3], [2, 3]]),
                paths([[2, 3], [2, 3, 5]]),
                paths([[2, 3, 5], [2, 3, 5]]),
                cycle([3, 5]),
                cycle([3, 5, 7]),
            ]
        ],
        "unsigned_control": failed,
    }
