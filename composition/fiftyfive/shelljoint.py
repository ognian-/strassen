"""A clipped square centre, an ordered centre, a polynomial, and a switch."""

from collections import Counter
from itertools import combinations, product
from math import prod

import sympy as sp

from ..fiftyfour.corrections import formulas
from ..liv_pilot.shells import point


def ring(p, r):
    return {
        (p[0] + x, p[1] + y)
        for x, y in product(range(-r, r + 1), repeat=2)
        if max(abs(x), abs(y)) == r
    }


def lists(p, r, N, rule):
    s = ring(point(p), r)
    if rule == "open":
        return s
    return s & {point(i) for i in range(1, p if rule == "past" else N + 1)}


def minimal(N, r, rule):
    L = [lists(i, r, N, rule) for i in range(1, N + 1)]
    counts = Counter()
    examples = {}
    for h in range(1, 5):
        for P in combinations(range(N), h):
            if set.intersection(*(L[i] for i in P)):
                continue
            if h > 1 and not all(
                set.intersection(*(L[i] for i in P if i != k)) for k in P
            ):
                continue
            counts[h] += 1
            examples.setdefault(h, [i + 1 for i in P])
    return [[h, n, examples[h]] for h, n in sorted(counts.items())]


def ordered_one():
    # Earlier/later offsets in the 5-by-5 neighborhood suffice.
    where = {point(i): i for i in range(1, 226)}
    shapes = Counter()
    for i in range(1, 122):
        x, y = point(i)

        def delta(q, x=x, y=y):
            return q[0] - x, q[1] - y

        earlier = {p for p in ring((x, y), 1) if where[p] < i}
        neighbors = ring((x, y), 1) | ring((x, y), 2)
        later = {q for q in neighbors if where[q] > i}
        pattern = (tuple(sorted(map(delta, earlier))), tuple(sorted(map(delta, later))))
        shapes[pattern] += 1
        sets = {frozenset(earlier & ring(q, 1)) for q in later}
        for a, b, c in combinations(sets, 3):
            assert not (a & b and b & c and c & a) or a & b & c
    return len(shapes)


def sharp(r):
    assert r >= 2
    t = r * r + r + 1
    P = [t, t + r, t + 2 * r + 3, t + 3 * r + 3]
    X = [point(i) for i in P]
    assert len({x for x, y in X}) == len({y for x, y in X}) == 2
    assert not set.intersection(*(ring(x, r) for x in X))
    y = []
    for j in P:
        x = set.intersection(*(ring(point(i), r) for i in P if j != i))
        assert len(x) == 1
        p = x.pop()
        assert p in {point(i) for i in range(1, t)}
        y.append(p)
    return [P, X, y]


def spiral(X, Y):
    r = max(abs(X), abs(Y))
    if r == 0:
        return 1
    start = (2 * r - 1) ** 2 + 1
    for side in range(4):
        if X == r and Y > -r:
            return start + 2 * r * side + Y + r - 1
        X, Y = Y, -X
    raise AssertionError


def coefficients(values):
    w = values.copy()
    h = 1
    while h < len(w):
        for j in range(len(w)):
            if j & h:
                w[j] -= w[j ^ h]
        h *= 2
    return w


def switch(steps):
    d = len(steps)
    gain = 8 * (d - 1 + sum(steps)) + 2
    y = []
    for j in range(1 << d):
        b = [j >> i & 1 for i in range(d)]
        x = d - 1 + sum(a * z for a, z in zip(steps, b, strict=True))
        h = sum(b) + x - d + 1
        val = spiral(x, h)
        assert point(val) == (x, h)
        east = 4 * x * x - 3 * x + 1 + h
        # Ordered quadratic auxiliary costs. Last expression is the readout.
        partial = b[0]
        for z in b[1:-1]:
            partial *= z
        flag = partial * b[-1]
        assert flag == int(h > x)
        if d >= 4:
            t = b[0] * b[1] + b[2] * b[3]
            double = t * t - t
            for z in b[4:]:
                double *= z
        else:
            double = 2 * flag
        assert val == east + gain * flag == east + (gain // 2) * double
        y.append(val)
    w = coefficients(y)
    assert w[-1] == gain and all(
        not w[j] for j in range(len(w) - 1) if j.bit_count() > 2
    )
    return [d, gain, d - 2, max(1, d - 3), y if d <= 4 else len(set(y))]


def rays(labels, values):
    n = len(labels)
    mod = 5 ** (n - 1)
    assert set.intersection(*(lists(i, 5, 121, "past") for i in labels)) == {(0, 0)}
    assert all((i - j) % 5 == 0 and (i - j) % 25 for i, j in combinations(labels, 2))
    assert all(z % 5 ** (n - 2) == 0 for z in values)

    def divided(K, order):
        # Denominators lose exactly order powers of 5.
        return (
            sum(
                (values[i] // 5**order)
                * pow(prod((labels[i] - labels[j]) // 5 for j in K if j != i), -1, mod)
                for i in K
            )
            % mod
        )

    tests = []
    for K in combinations(range(n), n - 1):
        poly = []
        for j in range(n - 1):
            poly.append(divided(K[: j + 1], j))
        assert all(
            (
                sum(
                    z * prod(labels[i] - labels[t] for t in K[:j])
                    for j, z in enumerate(poly)
                )
                - values[i]
            )
            % mod
            == 0
            for i in K
        )
        tests.append(poly)
    t = (
        sum(
            (values[i] // 5 ** (n - 2))
            * pow(prod((labels[i] - labels[j]) // 5 for j in range(n) if j != i), -1, 5)
            for i in range(n)
        )
        % 5
    )
    assert t
    return [labels, values, tests, t]


def run(times, inputs):
    # All fourteen readouts checked on both original cubes by the symbolic control.
    f = formulas()
    x, y, z = sp.symbols("x y z")
    h = x * (1 + y)
    v = sp.sqrt(1 + y) - 1
    w = z * (1 + x)
    u = 1 + v
    q = (1 + u * u * (u * u - 1)) ** 2 - 1
    a = q * ((2 - h * w / 5) ** 2 - 4)
    term = sp.diff(a, x, y, z).subs({x: 0, y: 0, z: 0})
    assert term == -sp.Rational(8, 5)
    rule = {}
    for r in [1, 2, 3]:
        rule[str(r)] = {k: minimal(25, r, k) for k in ("open", "board", "past")}
    return {
        "centres": rule,
        "radius_one_types": ordered_one(),
        "past": [sharp(r) for r in range(2, 17)],
        "rays": [
            rays([86, 96, 106, 116], [25, 0, 25, 0]),
            rays([86, 96, 101, 106, 116], [0, 0, 125, 0, 0]),
        ],
        "Jones": [f["other"], str(term)],
        "seams": [
            [switch(P) for P in [list(range(d)), [2**i for i in range(d)]]]
            for d in range(3, 13)
        ],
    }
