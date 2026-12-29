"""Classify single requests by compatibility under arbitrary future insertions."""

from collections import Counter

from ..fiftysix.raystrip import profile
from ..liv_pilot.shells import index

SITES = ((1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1))
SLOPES = (-3, -1, 0, 1, 3)


def valuation(t, N):
    for j in range(N):
        if t % 5:
            return j
        t //= 5
    return N


def anchor(x, N):
    """Can a nonzero low corner impose a unit derivative at this zero?"""
    t = valuation(x, N)
    return 3 * t < N or (t % 2 == 0 and 3 * t < 2 * N and (x // (5**t)) % 5 in (1, 4))


def kind(n, y, N):
    p = 5**N
    n %= p
    y %= p
    if y % 5:
        if (n % 5, y % 5) == (2, 4):
            return ("critical", y)
        return ("regular", n % 5, y % 5)
    if n % 5 == 4:
        assert not y
        return None
    if n % 5 != 1 or N < 4:
        assert not y
        return ("zero", n % 5)
    if y:
        return ("small", n, y)
    x = (n - 1) % p
    if anchor(x, N):
        return ("pinned", x)
    return ("flat", x % (p // 5))


def predictions(N):
    J = (N + 2) // 3
    units = 5 ** (N - 1)
    R = units - 5 ** (N - J)
    C = sum(4 * 5 ** (N - 2 * s - 1) for s in range(1, J))
    U = sum(2 * 5 ** (N - 2 * s - 1) for s in range(1, J) if 2 * s >= J)
    return {
        "regular": 7,
        "critical": units,
        "zero": 3 if N >= 4 else 4,
        "small": R + C,
        "pinned": R + U,
        "flat": (5 ** (N - J) - U) // 5 if N >= 4 else 0,
    }


def dictionary(N):
    p = 5**N
    tags = {}
    for r in range(5, 5 + p):
        for i, (u, v) in enumerate(SITES):
            n = index(u * r, v * r)
            assert n == 1 + 4 * r * r + SLOPES[i] * r
            y = (r * u) ** 2 * r * v % p
            for cut in (0, i + 1) if i < 4 else (0,):
                a = (n + 8 * r * (i < cut)) % p
                tags.setdefault((a, y), (r, cut, i))
    assert all((n, 0) in tags for n in range(p))
    return tags


def groups(N):
    catalog = dictionary(N)
    names = {}
    for x in sorted(catalog):
        names.setdefault(kind(*x, N), []).append(x)
    skipped = names.pop(None)
    assert len(skipped) == 5 ** (N - 1)
    tally = Counter(x[0] for x in names)
    assert tally == Counter(predictions(N))
    return catalog, names


def accept(rows):
    return profile([(0, 0, 0, n, y) for n, y in rows], True) is not None


def distinguisher(a, b):
    # All rows here are representatives at N=4. Each context extends both sides.
    n, y = a
    m, t = b
    if n % 5 != m % 5:
        return [(n, 0)] if y else [((5, 1), (61, 27), (17, 8), (13, 1))[n % 5]]
    if not accept((a, b)):
        return [a]
    assert n % 5 == m % 5 == 1
    if y or t:
        # All positive low values have valuation three at this precision.
        # Distinct values at the same address already failed the pair test.
        return [(n if y else m, 0)]
    for v in (a, b):
        if anchor(v[0] - 1, 4):
            for r in range(5, 625, 5):
                for d in (0, 8):
                    z = ((1 + 4 * r * r + d * r) % 625, r**3 % 625)
                    if z[1] and (z[0] - v[0]) % 125 == 0 and z[0] != v[0]:
                        return [v, z]
    z = (1 + 4 * 5**2 + 8 * 5, 125)
    return [a, ((z[0] + 25) % 625, 0), z]


def run(times, inputs):
    results = {}
    for N in range(1, 7):
        catalog, names = groups(N)
        results[N] = {
            "literal": len(catalog),
            "types": len(names),
            "classes": predictions(N),
        }
        if N == 4:
            reps = [v[0] for v in names.values()]
            tests = Counter()
            # Different balls have disjoint tests. Verify only inside each ball here.
            for j, a in enumerate(reps):
                for b in reps[:j]:
                    if a[0] % 5 != b[0] % 5:
                        assert (a[0], 0) in catalog and (b[0], 0) in catalog
                        continue
                    u = distinguisher(a, b)
                    assert all(q in catalog for q in u)
                    assert accept((a, *u)) != accept((b, *u))
                    tests[len(u)] += 1
            results[N]["within"] = sorted(tests.items())
            results[N]["witness"] = [
                [list(k), v[0], catalog[v[0]]] for k, v in names.items()
            ]
    return results
