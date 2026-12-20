"""CZ support restrictions on four or more singleton columns."""

import json
from collections import Counter, defaultdict
from itertools import combinations, product
from fractions import Fraction
from ..twentysix.square import run as earlier
from .common import get


def triples(d):
    # Intersect the open secant from 0 to a nonzero cube vertex with
    # every plane of three *other* vertices. Exclude parameter 1/2.
    result = []
    for weight in range(1, d + 1):
        m = (1 << weight) - 1
        table = defaultdict(list)
        for t in combinations(set(range(1, 1 << d)) - {m}, 3):
            a, b, c = t

            def col(j):
                return tuple(x >> j & 1 for x in (a, b, c, m))

            for i, j in combinations(range(d), 2):
                x, y, z, r = col(i)
                f, g, h, s = col(j)
                det = (x - z) * (g - h) - (y - z) * (f - h)
                if det:
                    break
            else:
                raise AssertionError(t)
            assert abs(det) == 1

            def coefficients(w):
                p = ((r * w - z) * (g - h) - (s * w - h) * (y - z)) // det
                q = ((s * w - h) * (x - z) - (r * w - z) * (f - h)) // det
                return p, q, 1 - p - q

            def error(w):
                u = coefficients(w)
                return [
                    sum(x * y for x, y in zip(u, col(k))) - w * col(k)[3]
                    for k in range(d)
                ]

            e = error(0)
            v = error(1)
            assert e != v or any(e)
            if e == v:
                continue
            w = next(Fraction(x, x - y) for x, y in zip(e, v) if x != y)
            if w in (0, 1, Fraction(1, 2)) or any(
                x + (y - x) * w for x, y in zip(e, v)
            ):
                continue
            weights = [
                x + (y - x) * w for x, y in zip(coefficients(0), coefficients(1))
            ]
            if all(weights):
                table[w].append(t)
        for w, sets in table.items():
            n = len(sets)
            k = max(
                len(L)
                for size in range(1, n + 1)
                for L in combinations(sets, size)
                if len(set().union(*L)) == 3 * size
            )
            assert k < 3 and (d == 4 or n == 1)
            result.append([d, m, str(w), sets, k])
    return result


def sign(x, y):
    return (-1) ** ((x & y).bit_count())


def run(times, inputs):
    # Preserve the old matchings and independent polynomial contradictions.
    from ..twentysix.common import ARCHIVE as XXV

    assert json.loads(json.dumps(earlier({}, XXV))) == get("square")
    masks = []
    for a, b in combinations(range(1, 16), 2):
        c = a ^ b
        if c < b:
            continue
        row = [sign(a, y) + sign(b, y) - sign(c, y) for y in range(16)]
        assert set(row) == {-3, 1}
        masks.append(
            (
                sum(1 << j for j in (a, b, c)),
                sum((x == -3) << i for i, x in enumerate(row)),
            )
        )
    spread = Counter()

    def visit(left, lines):
        if not left:
            assert len(lines) == 5
            for choices in product(*lines):
                union = 0
                for m in choices:
                    union |= m
                spread[union.bit_count()] += 1
            return
        for line, v in masks:
            if line & left == line and line & (left & -left):
                a, b, c = [i for i in range(1, 16) if line >> i & 1]
                extra = [
                    sum((sign(x, y) == sign(z, y) == -1) << y for y in range(16))
                    for x, z in combinations((a, b, c), 2)
                ]
                assert extra[0] == v
                visit(left ^ line, [*lines, extra])

    visit(65534, [])
    assert min(spread) >= 10
    sizes = Counter()
    for s in range(4, 9):
        for rest in combinations(range(1, 16), s - 1):
            pairs = {x ^ y for x, y in combinations((0, *rest), 2)}
            if len(pairs) == s * (s - 1) // 2:
                sizes[s] += 1
    assert max(sizes) == 6
    # With one singleton in dimension three the other origin lies
    # in a triple with an opposite pair at another vertex.
    special = []
    for x in range(1, 8):
        for a, b, c in combinations(range(1, 8), 3):
            if a ^ b != c:
                continue
            for y, z in combinations((a, b, c), 2):
                neg = [j for j in range(8) if sign(y, j) == sign(z, j) == -1]
                assert len(neg) == 2
                for h in (1, -1):
                    vals = [
                        sign(8, j) + h * (sign(x, j) - sign(x + 8, j))
                        for j in range(16)
                    ]
                    assert Counter(vals) == {1: 12, -3: 4}
                special.append([x, y, z, neg])
    return dict(
        control=7350,
        identities=13,
        cap=sizes,
        nonunit=triples(3) + triples(4),
        union=spread,
        exceptional=special,
        interval=[44, 56],
    )
