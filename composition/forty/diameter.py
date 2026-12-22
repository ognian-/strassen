"""A reflected Pascal pair that pins the price. All tests are rational."""

from .geometry import F, root, distance


def run(times, inputs):
    tested = 0
    hits = []
    for n in range(1, 151):
        for j in range((n + 1) // 2):
            tested += 1
            a, b = 2 * (n - j) + 1, 2 * j + 1
            # (sqrt(a)+sqrt(b))² = 3(n+2)
            if 4 * a * b == (n + 4) ** 2:
                hits.append([n - j, j])
    assert hits[0] == [13, 1]
    sites = [(0, 0), (1, 0), (1, 1), (0, 1), (13, 1), (1, 13)]
    from itertools import product, combinations

    box = [
        [(root(t), root(t, True)) for x in p for t in [F(2 * x + 1, 2 * (2 + sum(p)))]]
        for p in sites
    ]

    def det(a, b, c, d, e, f):
        return (c - a) * (f - b) - (d - b) * (e - a)

    signs = {}
    for i, j, k in combinations(range(6), 3):
        if (i, j, k) == (2, 4, 5):
            continue
        vals = [det(*v) for v in product(*box[i], *box[j], *box[k])]
        assert min(vals) * max(vals) > 0
        for a, b, c in [(i, j, k), (j, k, i), (k, i, j)]:
            signs[a, b, c] = 1 if min(vals) > 0 else -1
            signs[b, a, c] = -signs[a, b, c]
    for tri, v in [((0, 2, 4), 1), ((0, 2, 5), 3)]:
        assert all(signs[tri[i - 1], tri[i], v] == signs[tri] for i in range(3))
    assert all(
        signs[j - 1 if j else 3, j, k] > 0
        for j in range(4)
        for k in range(4)
        if k not in (j, (j - 1) % 4)
    )
    # Every hull price as an actual expression in pair lengths.
    D = {(i, j): distance(sites[i], sites[j]) for i, j in combinations(range(6), 2)}
    assert 2 * D[2, 4][0] <= D[4, 5][1] and D[4, 5][0] <= 2 * D[2, 4][1]

    def tour(s):
        if s >> 4 == 3:
            s &= ~4
        S = [i for i in range(6) if s >> i & 1]
        edges = [
            (i, j)
            for i in S
            for j in S
            if i != j and all(signs[i, j, k] > 0 for k in S if k not in (i, j))
        ]
        assert len(edges) == (len({x for x, y in edges})) == len({y for x, y in edges})
        return [[*sorted(e)] for e in edges]

    hull = [tour(s) for s in range(1, 64)]
    return dict(
        sites=sites,
        tested=tested,
        translated=translates(),
        collinear=hits,
        orientations=[
            [i, j, k, signs[i, j, k]]
            for i, j, k in combinations(range(6), 3)
            if (i, j, k) in signs
        ],
        hulls=hull,
        price=[str(D[0, 1][i] + D[1, 2][i]) for i in (0, 1)],
    )


def translates():
    """Exact witnesses for nonsquares and limiting chords for square 2c+1."""
    from math import isqrt
    from itertools import product

    def unit(D):
        a = isqrt(D)
        step, d, t = 0, 1, a
        u, v, w, z = 0, 1, 1, 0
        while True:
            u, v = v, u + t * v
            w, z = z, w + t * z
            if v * v - D * z * z == 1:
                return v, z
            step = t * d - step
            d = (D - step * step) // d
            t = (a + step) // d

    def inside(c, a, b):
        # Coordinates multiplied by sqrt(2). Put B between A and
        # the reflected chord and strictly below the line from A to C.
        n = a + b
        rad = [
            F(2 * c - 1, 2 * c),
            F(2 * c + 1, 2 * c + 2),
            F(2 * c - 1, 2 * c + 1),
            F(2 * a + 1, n + 2),
            F(2 * b + 1, n + 2),
        ]
        bounds = [(root(r), root(r, True)) for r in rad]
        for s, t, r, x, y in product(*bounds):
            assert 2 * s < 1 + r < 2 * t and x > y
            assert (1 + r - 2 * s) * (x - y) > 2 * (1 - r) * (t - s)
        # Hyperbolic distance from C to the chord midpoint is bounded
        # by a radial change times an upper bound on d(atanh r)/dr.
        lower, h = bounds[1]
        m = (bounds[3][0] + bounds[4][0]) / 2
        M = (bounds[3][1] + bounds[4][1]) / 2
        return max(h - m, M - lower) / (1 - max(h, M) ** 2)

    rows = []
    for c in range(1, 51):
        D = 2 * c + 1
        exact = isqrt(D) ** 2 != D
        trial = []
        if exact:
            u, v = unit(D)
            t, q = 2 * u * u - 1, 2 * u * v
            assert t * t - D * q * q == 1 and t >= 7 and q % 2 == 0
            points = [((c + 1) * t + c - 1, D * q)]
        else:
            points = []
            for n in (10**4, 10**6, 10**8):
                d = 2 * round(F(isqrt(D) * (n + 1 - c), 2 * (c + 1)))
                points.append((n, d))
        for n, d in points:
            a, b = (n + d) // 2, (n - d) // 2
            assert a > b >= 0 and a + b == n and a - b == d
            assert ((c + 1) ** 2 * d**2 == D * (n - 2 * c) * (n + 2)) == exact
            gap = inside(c, a, b)
            trial.append([a, b, str(gap)])
        rows.append([c, exact, trial])
    return rows
