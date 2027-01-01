"""Compound words on cubic Fermat blocks are linear measurements on subset layers."""

from collections import Counter
from itertools import combinations, product
from math import comb

from .horizons import emit

BASIS = {
    0: (),
    1: ((1, 1, 1),),
    2: ((1, 1, 1, 0, 1, -1), (0, 0, 0, 1, 1, 1)),
    3: (
        (0, 0, 0, 0, 0, 1, 1, -1, 1, 1),
        (0, 0, 1, 1, 1, 0, 1, 1, -1, -1),
        (1, 1, 0, 1, 1, 0, 0, 0, 1, 1),
    ),
    4: (
        (0, 0, 0, 0, 0, 1, 1, -1, 1, 1, 0, 0, 0, 0, 0),
        (0, 0, 1, 1, 1, 0, 1, 1, -1, -1, 0, 0, 0, 0, 0),
        (1, 1, 0, 1, 1, 0, 0, 0, 1, 1, 0, 0, 0, 0, 0),
        (0, 0, 0, 1, -1, 0, 1, -1, 0, 1, 1, 1, 1, 1, 1),
    ),
}


def sign(x):
    return (x + 1) % 3 - 1


def dot(x, y):
    return sum(a * b for a, b in zip(x, y))


def frame(h):
    indices = [
        s for s in product((0, 1, -1), repeat=h) if next((x for x in s if x), 0) == 1
    ]
    matrix = [[sign(dot(s, t)) for t in indices] for s in indices]
    assert all(
        dot(x, y) == (i == j) * 3 ** (h - 1)
        for i, x in enumerate(matrix)
        for j, y in enumerate(matrix)
    )
    return matrix


def lifts():
    """Shorten the nine positions by a repeated column. Test every lift of the forced six."""
    short = BASIS[2]
    dist = Counter()
    for height in product(range(3), repeat=6):
        if sum(height) % 3:
            continue
        tests = [
            3 + sum(sign(d + x * a + y * b) for d, a, b in zip(height, *short))
            for x, y in product(range(3), repeat=2)
        ]
        hits = tests.count(0)
        assert hits
        dist[hits] += 1
    assert sum(dist.values()) == 243
    return sorted(dist.items())


def price(b):
    h = sum(b >= i for i in [3, 6, 10, 15])
    rows = [r + (0,) * (b - len(r)) for r in BASIS[h]]
    zero = (0,) * b
    weights = Counter()
    for coefficients in product(range(3), repeat=h):
        w = tuple(sign(dot(coefficients, c)) for c in zip(*rows)) if h else zero
        assert sum(w) % 3 == 0 and (sum(w) == 0) == (not any(coefficients))
        weights[sum(w)] += 1
    # Build annihilator readings by eliminating the last block using sum zero.
    pivots = []
    q = 0
    for j in range(b - 1):
        p = next((i for i in range(q, h) if rows[i][j] % 3), None)
        if p is None:
            continue
        rows[p], rows[q] = rows[q], rows[p]
        pivot = rows[q]
        rows[q] = tuple(sign(x * pivot[j]) for x in pivot)
        for i in range(h):
            if i != q:
                rows[i] = tuple(
                    sign(x - rows[i][j] * y) for x, y in zip(rows[i], rows[q])
                )
        pivots.append(j)
        q += 1
    assert q == h
    probes = []
    missing = {}
    for j in sorted(set(range(b - 1)) - set(pivots)):
        probe = [int(i == j) for i in range(b)]
        for i, col in enumerate(pivots):
            probe[col] = -rows[i][j]
        assert all(dot(r, probe) % 3 == 0 for r in rows)
        probes.append(probe)
    sizes = []
    for k in range(b + 1):
        answers = {}
        for subset in combinations(range(b), k):
            values = tuple(sum(row[j] for j in subset) % 3 for row in probes)
            assert values not in answers
            answers[values] = subset
        sizes.append(len(answers))
        assert len(answers) == comb(b, k)
        for i in range(len(probes)):
            if i in missing:
                continue
            seen = {}
            for y, subset in answers.items():
                key = y[:i] + y[i + 1 :]
                if key in seen:
                    missing[i] = [seen[key], subset]
                    break
                seen[key] = subset
    assert len(missing) == len(probes)
    return {
        "blocks": b,
        "blind_basis": rows,
        "blind_imbalance": sorted(weights.items()),
        "tariff": len(probes),
        "loop_coefficients": probes,
        "injective_layers": sizes,
        "first_collision_without_loop": [missing[i] for i in range(len(probes))],
    }


def run():
    """Exact measurements on equal cardinality subsets and the corresponding cubic pencils."""
    data = [price(b) for b in range(2, 17)]
    assert [a["tariff"] for a in data] == [
        1,
        1,
        2,
        3,
        3,
        4,
        5,
        6,
        6,
        7,
        8,
        9,
        10,
        10,
        11,
    ]
    return {
        "projective_sign_matrices": [frame(i) for i in (2, 3)],
        "lift_hits": lifts(),
        "cases": data,
    }


if __name__ == "__main__":
    emit(run)
