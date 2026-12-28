"""First-return incidence, cyclotomic interactions and additive cycles."""

from collections import Counter
from fractions import Fraction
from itertools import combinations
from math import gcd, prod
from time import perf_counter

from sympy import Matrix, cyclotomic_poly, resultant, symbols
from sympy.matrices.normalforms import smith_normal_form


def polygons(limit):
    full, exact, earlier = {}, {}, set()
    for n in range(1, limit + 1):
        full[n] = {Fraction(i, n) for i in range(n)}
        exact[n] = full[n] - earlier
        earlier.update(full[n])
    return full, exact


def plus(a, b):
    return {(x + y) % 1 for x in a for y in b}


def additive(e):
    twice = plus(e, e)
    return twice | plus(twice, e)


def reduction(edges):
    # Edges go from smaller to larger time. Test paths of any length.
    reach = {}
    out = set()
    for a, b in sorted(edges, key=lambda x: (-x[0], x[1])):
        known = reach.setdefault(a, set())
        if b not in known:
            out.add((a, b))
        known.add(b)
        known.update(reach.get(b, ()))
    return out, {(a, b) for a in reach for b in reach[a]}


def interaction(limit):
    full, exact = polygons(limit)
    t = symbols("t")
    poly = {n: cyclotomic_poly(n, t, polys=True) for n in full}
    closed = {n: additive(e) for n, e in exact.items()}
    assert closed == full
    missing = [n for n, e in exact.items() if e | plus(e, e) != full[n]]
    assert min(missing) == 6
    edges = {}
    for a, b in combinations(full, 2):
        norm = abs(int(resultant(poly[a], poly[b])))
        if norm != 1:
            edges[a, b] = norm
    covers, reach = reduction(edges)
    incidence = {(a, b) for a, b in combinations(full, 2) if full[a] < full[b]}
    assert incidence == reach
    assert covers == {
        (a, b)
        for a, b in incidence
        if not any(full[a] < s < full[b] for s in full.values())
    }
    by_sum = {n for n, e in exact.items() if n > 1 and plus(e, e) <= e | exact[1]}
    assert by_sum == {b for a, b in covers if a == 1}
    for a, b in incidence:
        shell = plus(exact[b], closed[a]) | closed[a]
        assert (plus(shell, shell) <= shell) == ((a, b) in covers)
    small = {e for e in edges if e[1] <= 4 and 2 not in e}
    assert (1, 4) in reduction(small)[0] - covers
    levels = {}
    for k in (40, limit):
        levels[str(k)] = [
            k * (k - 1) // 2,
            sum(b <= k for a, b in edges),
            sum(b <= k for a, b in covers),
        ]
    return {
        "levels": levels,
        "edges": [[a, b, w, int((a, b) in covers)] for (a, b), w in edges.items()],
        "from_identity": sorted(by_sum),
        "need_three": missing,
        "without_two_through_four": sorted(reduction(small)[0]),
    }, edges


def advance(counts, choices, modulus=None):
    out = Counter()
    for x, w in counts.items():
        for y in choices:
            key = x + y
            out[key if modulus is None else key % modulus] += w
    return out


def subsets(steps, modulus):
    rows = [Counter({0: 1})]
    for e in steps:
        rows += [advance(c, e, modulus) for c in rows]
    return rows


def layer(n, modulus):
    assert modulus % n == 0
    return [j * (modulus // n) for j in range(1, n) if gcd(j, n) == 1]


def circulation(times, period):
    # Count the lifted sums, projecting to the circle only at the end.
    rows = []
    for side in (0, 1, -1):
        c = Counter({0: 1})
        for i, n in enumerate(times):
            step = layer(n, period)
            if i == 0 and side:
                step = [x for x in step if side * (period - 2 * x) > 0]
            c = advance(c, step)
        rows.append([c[k * period] for k in range(1, len(times))])
    assert rows[0] == rows[0][::-1]
    assert rows[1] == rows[2][::-1]
    assert rows[0] == [x + y for x, y in zip(*rows[1:])]
    return rows


def local_count(p, d):
    top = (p - 1) ** d + (p - 1) * (-1) ** d
    assert top % p == 0
    return top // p


def prefix(times, period):
    """Keep the first cut crossing on the marked half of closed walks."""
    counts = {}
    first = [x for x in layer(times[0], period) if 2 * x < period]
    for t in times[1:]:
        remaining = Counter({0: 1})
        for u in times[1:]:
            if u != t:
                remaining = advance(remaining, layer(u, period), period)
        cuts = [0, 0]
        for x in first:
            for y in layer(t, period):
                cuts[(x + y) // period] += remaining[-(x + y) % period]
        counts[str(t)] = cuts
    return counts


def circuits():
    labels = [2, 3, 5, 7, 11]
    graph = list(combinations(labels, 2))
    names = [a * b for a, b in graph]
    # This separate board also contains 77, beyond the initial interval.
    t = symbols("t")
    polys = [cyclotomic_poly(n, t, polys=True) for n in names]
    pairs = [abs(int(resultant(a, b))) for a, b in combinations(polys, 2)]
    assert pairs == [1] * 45
    period = prod(labels)
    steps = [layer(n, period) for n in names]
    left = subsets(steps[:5], period)
    right = subsets(steps[5:], period)
    minimal, spectra = [], Counter()
    for mask in range(1, 1 << len(graph)):
        a, b = left[mask % 32], right[mask // 32]
        if len(a) > len(b):
            a, b = b, a
        ways = sum(v * b[-x % period] for x, v in a.items())
        degree = Counter(
            p for i, edge in enumerate(graph) if mask >> i & 1 for p in edge
        )
        assert ways == prod(local_count(p, d) for p, d in degree.items())
        if ways:
            spectra[mask.bit_count()] += 1
            if not any(mask & m == m for m in minimal):
                minimal.append(mask)
                assert set(degree.values()) == {2}
                assert ways == prod(p - 1 for p in degree)
    assert Counter(m.bit_count() for m in minimal) == {3: 10, 4: 15, 5: 12}
    rows = [[names[i] for i in range(len(names)) if m >> i & 1] for m in minimal]
    return {
        "layers": names,
        "unit_products": len(pairs),
        "subsets_checked": (1 << len(graph)) - 1,
        "nonzero_per_size": [spectra[k] for k in range(1, 11)],
        "minimal": rows,
        "triangle": circulation([6, 15, 10], 30),
        "pentagon": circulation([6, 15, 35, 77, 22], period),
        "marked_prefix": prefix([6, 15, 35, 77, 22], period),
    }


def gluing():
    # Coordinates are residues at 1, -1, then coefficients modulo t^2+1.
    mat = Matrix([[1, 1, 1, 1], [1, -1, 1, -1], [1, 0, -1, 0], [0, 1, 0, -1]])
    target = Matrix([2, 0, 0, 0])
    pairs = []
    for keep, coef in [
        ([0, 1], [1, 1, 0, 0]),
        ([0, 2, 3], [1, 0, 1, 0]),
        ([1, 2, 3], [0, 0, 0, 0]),
    ]:
        assert mat[keep, :] * Matrix(coef) == target[keep, :]
        pairs.append(coef)
    assert mat.inv() * target == Matrix([Fraction(1, 2)] * 4)
    return {
        "pair_polynomials": pairs,
        "joint_smith": [abs(int(x)) for x in smith_normal_form(mat).diagonal()],
    }


def run(times, inputs):
    started = perf_counter()
    board, _ = interaction(64)
    times["board"] = perf_counter() - started
    started = perf_counter()
    high = circuits()
    times["circuits"] = perf_counter() - started
    return {"board": board, "circuits": high, "gluing": gluing()}
