"""First-return prices for adaptive twist orders. Uses both the compressed cover
and independent direct comparisons of full multiplicity arrays.
"""

from functools import cache
from itertools import combinations_with_replacement, product
from math import gcd, lcm


@cache
def divisors(n):
    return tuple(i for i in range(1, n + 1) if n % i == 0)


@cache
def totient(n):
    return sum(gcd(n, i) == 1 for i in range(1, n + 1))


@cache
def down(d):
    return frozenset(divisors(d))


def choices(m, r):
    all_d = tuple(m // h for h in divisors(m) if h <= r)
    return tuple(
        sorted(d for d in all_d if not any(d != j and d % j == 0 for j in all_d))
    )


def weight(d):
    return sum(map(totient, d))


def verify(k, r, cover):
    assert all(1 <= n <= k and down(n) <= cover for n in cover)
    assert all(any(m % j == 0 and m // j <= r for j in cover) for m in range(1, k + 1))
    return weight(cover)


def cover(k, r):
    assert r > 0 and k >= 0
    obligations = [choices(m, r) for m in range(1, k + 1)]
    required = frozenset(
        d for row in obligations if len(row) == 1 for d in down(row[0])
    )
    pending = [row for row in obligations if not required.intersection(row)]
    visited = 0

    @cache
    def solve(s):
        nonlocal visited
        visited += 1
        uncovered = next((x for x in reversed(pending) if not s.intersection(x)), None)
        if not uncovered:
            return s
        return min((solve(s | down(i)) for i in uncovered), key=weight)

    answer = solve(required)
    return verify(k, r, answer), sorted(answer), visited


def formula(k, r):
    assert 1 <= r <= 3
    if r == 1:
        chosen = set(range(1, k + 1))
    elif r == 2:
        chosen = {n for n in range(1, k + 1) if n % 2 or n * 2 <= k}
    else:
        chosen = {
            n
            for n in range(1, k + 1)
            if gcd(n, 6) == 1 or (n % 3 and 2 * n <= k) or 3 * n <= k
        }
        chosen -= {n for n in chosen if n % 6 == 0 and k < 6 * n and 9 * n <= 2 * k}
    return verify(k, r, chosen)


def brute(k, r):
    # All families of layer sizes, including non-ideals before filtering.
    value = k * k + 1
    for b in range(1 << k):
        d = {i + 1 for i in range(k) if b >> i & 1}
        if all(down(n) <= d for n in d) and all(
            any(j * h == v for j in d for h in range(1, r + 1)) for v in range(1, k + 1)
        ):
            value = min(value, weight(d))
    return value


def power_rows(l, m, r, assignment):
    return tuple(
        tuple(sorted((x + j * k * (l // m)) % l for x, j in assignment))
        for k in range(1, r + 1)
    )


def blocked(l, m, r, u, endpoint):
    seen = {}
    for choice in product(range(r + 1), repeat=len(u)):
        data = tuple(sorted(zip(u, choice, strict=True)))
        tag = tuple(x for x, j in data if j == r) if endpoint else data
        out = power_rows(l, m, r, data)
        if seen.setdefault(out, tag) != tag:
            return True
    return False


def direct(k, r):
    l = lcm(*range(1, k + 1))
    cost, d, _ = cover(k, r)
    tested = 0
    for n in range(1, cost):
        # Translate one entry to zero. Multiplicity and all placements of
        # the remaining entries are allowed. Fail even for the easier
        # adversarial objective of changing any one list.
        for u in combinations_with_replacement(range(l), n - 1):
            tested += 1
            assert not all(blocked(l, m, r, (0, *u), False) for m in range(k, 0, -1))
    h = tuple(sorted({i * l // j for j in d for i in range(j)}))
    assert len(h) == cost
    assert all(blocked(l, m, r, h, True) for m in range(1, k + 1))
    return tested


def mixed():
    u = (2, 3, 4)
    signed = (0, 0, 1, -1, 1, 0)
    coeff = (1, 1, 0, -1, -1)

    def data(sign):
        return [
            (x, j) for x in u for j, a in enumerate(coeff) if sign * signed[x] * a > 0
        ]

    a, b = data(1), data(-1)
    assert sorted(x for x, _ in a) == sorted(x for x, _ in b) == sorted(2 * u)
    assert power_rows(6, 6, 4, a) == power_rows(6, 6, 4, b)
    assert sorted(x for x, i in a if i == 4) != sorted(x for x, i in b if i == 4)
    for m in [2, 3, 6]:
        assert all(any((i + (6 // m) * j) % 6 not in u for j in range(m)) for i in u)
    return {"first": a, "second": b, "powers": power_rows(6, 6, 4, a)}


def run():
    brute_checks = formulas = assignments = 0
    for r in range(1, 6):
        for k in range(1, 12):
            assert cover(k, r)[0] == brute(k, r)
            brute_checks += 1
        for k in range(1, 5):
            assignments += direct(k, r)
    for r in range(1, 4):
        for k in range(1, 121):
            assert cover(k, r)[0] == formula(k, r), (r, k)
            formulas += 1
    examples = []
    for r in range(1, 8):
        for k in (6, 12, 24, 27, 36, 60):
            price, d, states = cover(k, r)
            examples.append(
                {
                    "slots": r,
                    "orders_through": k,
                    "vertices": price,
                    "layers": d,
                    "states": states,
                }
            )
    minimum = []
    for n in (1, 6, 18, 36, 132, 216):
        row = []
        for r in range(1, 6):
            k = 1
            while cover(k, r)[0] <= n:
                k += 1
            row.append(k)
        minimum.append([n, *row])
    return {
        "profiles": examples,
        "thresholds": minimum,
        "proper_cover_searches": brute_checks,
        "formula_checks": formulas,
        "direct_lists": assignments,
        "mixed": mixed(),
    }
