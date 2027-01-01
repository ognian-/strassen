"""Rational jet bounds and Fermat support tests, with no numerical periods."""

from collections import Counter
from itertools import product
from math import comb, gcd

from ._write import emit


def degree_bound(n, d):
    """Count all columns of the pole reductions including the extra derivative pole."""
    variables = n + 2
    r = h = column_cost = 0
    for j in range(1, n + 3):
        degree = j * d - variables
        if degree < 0:
            continue
        total = comb(degree + variables - 1, variables - 1)
        rank = sum(
            (-1) ** i
            * comb(variables, i)
            * comb(degree - (d - 1) * i + variables - 1, variables - 1)
            for i in range(degree // (d - 1) + 1)
        )
        r += rank
        if j <= n // 2:
            h += rank
        column_cost += total - rank
    assert r * d == (d - 1) ** variables + d - 1
    return {
        "primitive": r,
        "test_rank": h,
        "columns": column_cost,
        "upper_order": (r - h) + column_cost * comb(r - h + 1, 2),
        "loop_bound": variables * (d - 1) ** (variables - 1),
    }


def orbit(v, d):
    return sorted({tuple(x * u % d for x in v) for u in range(1, d) if gcd(u, d) == 1})


def monomials(degree, variables):
    if variables == 1:
        yield (degree,)
        return
    for i in range(degree + 1):
        for suffix in monomials(degree - i, variables - 1):
            yield (i, *suffix)


def needed(a, v, d, q):
    """Number of extra pole reductions required at order q."""
    return sum((q * m + x) // d for m, x in zip(a, v, strict=True))


def order(a, vectors, d):
    return next(
        q for q in range(1, d + 1) if any(needed(a, v, d, q) < q for v in vectors)
    )


def direct(a, v, d):
    """Search the actual monomial complements without the floor test."""
    for q in range(1, d + 1):
        for b in monomials(q - 1, len(a)):
            if all(d - 1 - x + d * y >= q * m for m, x, y in zip(a, v, b, strict=True)):
                return q
    raise AssertionError("no complementary numerator")


def pure_cost(x, d, k):
    return next(q for q in range(1, d + 1) if d - 1 - x + d * (q - 1) >= q * k)


def middle(n, d):
    target = (n // 2 + 1) * d
    return [v for v in product(range(1, d), repeat=n + 2) if sum(v) == target]


def population(n, d):
    """First variable representative by symmetry. Count only Hodge unit orbits."""
    vs = middle(n, d)
    rational = set()
    for v in vs:
        group = orbit(v, d)
        if all(sum(w) == sum(v) for w in group):
            rational.add(tuple(group))
    bounds = degree_bound(n, d)
    assert len(vs) == bounds["primitive"] - 2 * bounds["test_rank"]
    result = {}
    for k in range(1, d):
        complex_max = max(pure_cost(v[0], d, k) for v in vs)
        real_max = max(pure_cost(min(v[0], d - v[0]), d, k) for v in vs)
        rational_max = max(
            min(pure_cost(v[0], d, k) for v in group) for group in rational
        )
        values = [complex_max, real_max, rational_max]
        divisor = max(i for i in range(1, d) if d % i == 0)
        assert values == [(u // (d - k)) + 1 for u in (d - 1, d // 2, divisor)]
        result[str(k)] = values
    return {
        "middle": len(vs),
        "rational_orbits": len(rational),
        "pure_max_complex_real_rational": result,
    }


def all_monomials(d):
    """All (p,p) characters on the surface, and every section monomial at k=d-1."""
    vs = middle(2, d)
    groups = {tuple(orbit(v, d)) for v in vs}
    groups = [g for g in groups if all(sum(w) == 2 * d for w in g)]
    single = Counter()
    rational = Counter()
    for a in monomials(d - 1, 4):
        times = {v: direct(a, v, d) for v in vs}
        assert all(order(a, [v], d) == q for v, q in times.items())
        single.update(times.values())
        rational.update(min(times[v] for v in group) for group in groups)
    return {
        label: {str(q): counts[q] for q in sorted(counts)}
        for label, counts in [("complex", single), ("rational", rational)]
    }


def radix(b, r):
    d = b**r
    a = tuple(d // b**j for j in range(1, r + 1) for _ in range(1, b))
    v = tuple(i * d // b for _ in range(r) for i in range(1, b))
    while len(v) < 4 or len(v) % 2:
        if len(v) % 2:
            v += (d // 2,)
            a += (0,)
        else:
            v += (1, d - 1)
            a += (0, 0)
    group = orbit(v, d)
    assert sum(a) == d - 1
    assert all(2 * sum(w) == d * len(v) for w in group)
    for w in group:
        assert all(needed(a, w, d, q) == q - q // d for q in range(1, d + 1))
    reduced = tuple(int(i > 0) for i in a)
    return {
        "dimension": len(v) - 2,
        "d": d,
        "powers": a,
        "character": v,
        "orbit_size": len(group),
        "orders_power_reduced": [order(a, group, d), order(reduced, group, d)],
    }


def control33():
    v = (19, 7, 13, 10, 28, 22)
    group = orbit(v, 33)
    assert len(group) == 20 and all(sum(w) == 99 for w in group)
    return {
        str(k): {
            "single": [pure_cost(x, 33, k) for x in v],
            "rational": [
                min(pure_cost(w[i], 33, k) for w in group) for i in range(len(v))
            ],
        }
        for k in (22, 29, 30, 31, 32)
    }


def run():
    cases = [(2, 4), (2, 5), (2, 6), (4, 3), (4, 4), (6, 4)]
    return {
        "uniform": {f"{n},{d}": degree_bound(n, d) for n, d in cases + [(4, 33)]},
        "powers": {f"{n},{d}": population(n, d) for n, d in cases},
        "surfaces": {str(d): all_monomials(d) for d in (4, 5)},
        "radix": {
            f"{b}^{r}": radix(b, r) for b, r in [(2, 2), (2, 3), (2, 5), (3, 2), (5, 1)]
        },
        "orbit33": control33(),
    }


if __name__ == "__main__":
    emit(run)
