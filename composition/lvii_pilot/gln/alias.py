"""Exact finite controls for cosine aliases, signed incidence and adaptive recovery."""

from collections import Counter
from fractions import Fraction as F
from itertools import combinations, product
from math import prod


def threshold(d):
    if d < 1:
        raise ValueError("use at least one clock")
    if d == 1:
        return 1
    return 3 * 2 ** (d - 3) if d % 2 else 2 ** (d - 2)


def reflect(x):
    return tuple(-a for a in x)


def separate(data):
    """Sum every line after dropping its clock coordinate."""
    for k in range(len(next(iter(data)))):
        row = Counter()
        for x, val in data.items():
            row[x[:k] + x[k + 1 :]] += val
        if any(row.values()):
            return False
    return True


def example(d):
    if d < 2:
        raise ValueError("need a genuinely joint example")
    if d % 2 == 0:
        data = {x: prod(x) for x in product((-1, 1), repeat=d)}
    else:
        circle = [(-1, 0), (0, 1), (1, -1)]
        data = {}
        for edge, sign, x in product(circle, (1, -1), product((-1, 1), repeat=d - 2)):
            e = edge if sign == 1 else edge[::-1]
            data[e + x] = sign * prod(x)
    assert separate(data)
    assert (0,) * d not in data
    assert {reflect(x): v for x, v in data.items()} == data
    assert Counter(data.values()) == {i: 2 * threshold(d) for i in (-1, 1)}
    return data


def mixed_failure(d):
    # On a translated box of positive frequencies put the extra phase at
    # i if d is even, 1 if d is odd. Signs in twice the real part cancel.
    data = {x: prod(x) for x in product((-1, 1), repeat=d)}
    assert separate(data)
    phase = 1j if d % 2 == 0 else 1
    for x, a in data.items():
        assert phase * a + phase.conjugate() * data[reflect(x)] == 0
    return sum(a > 0 for a in data.values())


def same_phase():
    # Coordinates on the first two axes use steps 3*sqrt(2) and 2*sqrt(3).
    # At h1+h2 the phases coincide, so only x+y and z matter.
    out = Counter()
    for (x, y, z), v in example(3).items():
        out[x + y, z] += v
    return not any(out.values())


def line_kernel(points):
    """Symmetric weights on an indicated support with vanishing marginals.

    Each line has two or three cells in a surviving small array. Eliminate
    rationally. The enumeration below has no nullity greater than one.
    """
    lines = {}
    for i, t in enumerate(points):
        for v in (t, reflect(t)):
            for a in range(len(t)):
                key = a, v[:a] + v[a + 1 :]
                lines.setdefault(key, []).append(i)
    if any(len(s) == 1 for s in lines.values()):
        return None
    mat = []
    for line in lines.values():
        vals = [F(0)] * len(points)
        for i in line:
            vals[i] += 1
        mat.append(vals)
    pivots = []
    for i in range(len(points)):
        k = len(pivots)
        u = next((v for v in range(k, len(mat)) if mat[v][i]), None)
        if u is None:
            continue
        pivots.append(i)
        mat[k], mat[u] = mat[u], mat[k]
        lead = mat[k][i]
        mat[k] = [x / lead for x in mat[k]]
        for j, row in enumerate(mat):
            if k != j and row[i]:
                mat[j] = [x - row[i] * y for x, y in zip(row, mat[k])]
    if len(pivots) == len(points):
        return None
    assert len(pivots) == len(points) - 1
    (free,) = set(range(len(points))) - set(pivots)
    v = [F(1)] * len(points)
    for k, i in enumerate(pivots):
        v[i] = -mat[k][free]
    if not all(v):
        return None
    data = {y: c for x, c in zip(points, v) for y in (x, reflect(x))}
    assert separate(data)
    return data


def small(d, k):
    """Exhaust inversion-paired supports below 2^(d+1), on k ternary axes."""
    if d not in (2, 3) or k not in range(d + 1):
        raise ValueError("bounded enumeration")
    grids = [(-1, 0, 1)] * k + [(-1, 1)] * (d - k)
    reps = [x for x in product(*grids) if x > reflect(x)]
    tried, full = 0, 0
    cases = Counter()
    for m in range(1, min(len(reps) + 1, 2**d)):
        for chosen in combinations(reps, m):
            tried += 1
            if any(
                {abs(t[i]) for t in chosen} != {abs(a) for a in grid}
                for i, grid in enumerate(grids)
            ):
                continue
            full += 1
            data = line_kernel(chosen)
            if data is None:
                continue
            n = sum(data[t] > 0 for t in chosen)
            pos, neg = sorted((n, m - n))
            assert neg >= threshold(d)
            # Directly check the geometric shape forced by the proof.
            if k:
                outer = {x[1:]: v for x, v in data.items() if x[0] == 1}
                shape = [{y[i] for y in outer} for i in range(d - 1)]
                assert all(len(s) == 2 for s in shape)
                assert set(product(*shape)) == set(outer)
                assert separate(outer)
                restored = Counter()
                for y, a in outer.items():
                    for x, sign in [((1,) + y, 1), ((0,) + y, -1)]:
                        restored[x] += a * sign
                        restored[reflect(x)] += a * sign
                assert {x: v for x, v in restored.items() if v} == data
            cases[f"{pos}+{neg}"] += 1
    return {"supports": tried, "using_every_level": full, "survivors": dict(cases)}


def gap(x):
    def f(t):
        return 1 / (F(1, 4) + t**2)

    return f(x) + f(x + 2) - f(1 - x) - f(x + 3)


def simplex(k, r):
    """Columns have sum 1. Strictly positive coordinates describe a face interior."""
    possible = Counter()
    for count in range(1, k + 1):
        for support in combinations(range(k), count):
            w = tuple(F(j in support, 2 * count) for j in range(k))
            b = tuple(1 - x for x in w)
            assert all(x > 0 for x in b) and sum(w) == F(1, 2)
            if sum(x > 0 for x in w + b) <= r:
                possible[count - 1] += 1
    return possible


def run():
    prices = {}
    for d in range(2, 11):
        assert len(example(d)) == 4 * threshold(d)
        prices[d] = [threshold(d), mixed_failure(d)]
    assert same_phase()
    values = [gap(F(1, 2)), gap(F(1))]
    assert values[0] > 0 > values[1]
    shapes = {f"{d},{k}": small(d, k) for d in (2, 3) for k in range(d + 1)}
    for d in (2, 3):
        assert (
            f"{threshold(d)}+{threshold(d)}"
            in shapes[f"{d},{2 * (d % 2)}"]["survivors"]
        )
    dimensions = {}
    for q in range(9):
        full, boundary = simplex(q + 1, 2 * q + 2), simplex(q + 2, 2 * q + 3)
        assert max(full) == max(boundary) == q
        assert full[q] == 1 and boundary[q] == q + 2
        dimensions[q] = {"full": dict(full), "boundary": dict(boundary)}
    return {
        "first_ambiguities": prices,
        "misaligned_mix": same_phase(),
        "endpoints": list(map(str, values)),
        "small": shapes,
        "simplex_faces": dimensions,
    }
