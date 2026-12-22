"""Small independent checks for the spectral and Killing-field assessment."""

from fractions import Fraction as F
from itertools import combinations, product
from math import acos, asinh, atan, fsum, isqrt, pi, prod, sqrt
from .thirtyeight.common import past


def root(z, upper=False):
    """Outward endpoint for sqrt(z), z rational."""
    scale = 10**16
    return F(isqrt(int(z * scale**2)) + int(upper), scale)


def distance(a, b):
    # Counts in two coordinates, each with a half-unit prior.
    t = (2 + sum(a)) * (2 + sum(b))
    parts = [(2 * x + 1) * (2 * y + 1) for x, y in zip(a, b, strict=True)]

    def bound(upper):
        c = root(t, upper) - sum(root(z, not upper) for z in parts) / 2
        # acosh(c) = 2 atanh(z), with the omitted positive tail
        # bounded above by a geometric series.
        z = root((c - 1) / (c + 1), upper)
        assert 0 < z < 1
        series = sum(z**k / k for k in range(1, 50, 2))
        if upper:
            series += z**51 / (51 * (1 - z * z))
        scale = 10**12
        return F(int(2 * scale * series) + int(upper), scale)

    return bound(False), bound(True)


def width(distances):
    """3D normalized Gaussian width via exterior angles, numerical only."""

    def d(i, j):
        return float(sum(distances[min(i, j), max(i, j)]) / 2)

    total = 0.0
    for i, j in combinations(range(4), 2):
        k, other = sorted(set(range(4)) - {i, j})
        length = d(i, j)

        def proj(v):
            return (length**2 + d(i, v) ** 2 - d(j, v) ** 2) / (2 * length)

        x, y = proj(k), proj(other)
        dot = (d(i, k) ** 2 + d(i, other) ** 2 - d(k, other) ** 2) / 2 - x * y
        norm = sqrt((d(i, k) ** 2 - x * x) * (d(i, other) ** 2 - y * y))
        total += length * acos(-dot / norm)
    return total / (2 * pi)


def interior(sites):
    """All three oriented subareas of the Klein triangle AEC are positive."""
    box = [
        [
            (
                root(F(2 * x + 1, 2 * (2 + sum(p)))),
                root(F(2 * x + 1, 2 * (2 + sum(p))), True),
            )
            for x in p
        ]
        for p in sites
    ]

    def cross(a, b, c, d, e, f):
        return (c - a) * (f - b) - (d - b) * (e - a)

    # A multi-affine polynomial attains its minimum on a corner.
    result = [
        min(cross(*p) for p in product(*box[i], *box[j], *box[1]))
        for i, j in [(0, 4), (4, 2), (2, 0)]
    ]
    assert min(result) > 0
    return list(map(str, result))


def four_points():
    sites = [(0, 0), (1, 0), (1, 1), (0, 1), (2, 0), (0, 2)]
    D = {(i, j): distance(sites[i], sites[j]) for i, j in combinations(range(6), 2)}

    # AB=AD, BC=DC on the swap square. Embed A and C on one
    # axis and B,D symmetrically about the plane through that axis.
    def square(i):
        a, b, c, d = [D[p][i] for p in [(0, 1), (1, 2), (0, 2), (1, 3)]]
        return a, b, c, d

    a, b, c, d = square(0)
    A, B, C, Dmax = square(1)
    xlo = (a * a - B * B + c * c) / (2 * C)
    xhi = (A * A - b * b + C * C) / (2 * c)
    height = a * a - (Dmax / 2) ** 2 - xhi * xhi
    gap = c + d - A - B
    assert min(xlo, height, gap) > 0
    # On a rival four-site set, exhibit a zero-sum Hilbert witness.
    labels = (0, 1, 2, 4)
    coeff = (3, -10, 1, 6)
    assert sum(coeff) == 0
    witness = 0
    for i, j in combinations(range(4), 2):
        t = coeff[i] * coeff[j]
        witness += t * D[labels[i], labels[j]][int(t < 0)] ** 2
    assert witness > F(19, 1000)
    w = width(D)
    # Merging both letters keeps the radial AC span and identifies B,D.
    radial = asinh(sqrt(3)) - asinh(1)
    assert float(c) <= radial <= float(C)
    delta = w - float(a + b + c + A + B + C) / 4
    assert 0 < delta < float(min(a, b))
    return dict(
        sites=sites,
        distances=[[i, j, str(lo), str(h)] for (i, j), (lo, h) in D.items()],
        square_height_squared_lower=str(height),
        square_pair_gap_lower=str(gap),
        width=w,
        extra_copy=delta,
        merged_width=radial,
        obstruction=[labels, coeff, str(witness)],
        klein_orientations_lower=interior(sites),
    )


def angle(m, i, increment=1):
    """Oriented increment angle of XXXVIII, in the radial boost frame."""
    h = sqrt(fsum(v for j, v in enumerate(m) if j != i))
    R = sqrt(1 + h * h)

    def primitive(x):
        return h * asinh(x / R) - 2 * atan(
            h * x / ((R + 1) * (sqrt(R * R + x * x) + R))
        )

    return primitive(sqrt(m[i] + increment)) - primitive(sqrt(m[i]))


def transport():
    from .thirtythree.pascal import integral, swap

    start = (0.5, 1.5, 2.5)
    steps = set()
    words = 0
    for _, walk, *_ in past(38, "metric")["cycles"]:
        axes = dict(zip(walk[0], (0, 1, 2, 1)))
        for w in walk[:-1]:
            m = list(start)
            for x in w:
                i = axes[x]
                steps.add((tuple(m), i))
                m[i] += 1
            words += 1
    for _, _, _, routes, _ in past(38, "links")["graphs"][0][0]:
        for _, path in routes:
            for _, ops, d in path:
                m = list(start)
                w = ops[:d] + [0] + ops[d:]
                axes = {x: i % 3 for i, x in enumerate(sorted(w))}
                for x in w:
                    i = axes[x]
                    steps.add((tuple(m), i))
                    m[i] += 1
                words += 1
    discrepancies = []
    for m, i in sorted(steps):
        h = sqrt(sum(m) - m[i])
        reference = integral(
            lambda x: h / (1 + sqrt(1 + h * h + x * x)), sqrt(m[i]), sqrt(m[i] + 1), 512
        )
        discrepancies.append(abs(reference - angle(m, i)))
    assert max(discrepancies) < 1e-12
    a = b = 0.5
    positive = (
        -angle((a, b), 0)
        + angle((a + 1, b), 1)
        + angle((a, b + 1), 0)
        - angle((a, b), 1)
    )
    old = swap(a, b, 1)
    assert abs(positive - old[3]) < 1e-12
    return dict(
        words=words, steps=len(steps), maximum_error=max(discrepancies), swap=positive
    )


def fisher():
    # Coarsen coordinates 0,1 into one. Rotation contribution is
    # (H_i v_j-H_j v_i)^2 / (4 H_i H_j (H_i+H_j)).
    def norm(H, v):
        return (sum(F(a * a, h) for h, a in zip(H, v)) - F(sum(v) ** 2, 1 + sum(H))) / 4

    def merge(x):
        return (x[0] + x[1], x[2])

    n = zero = 0
    for H in product([F(1, 2), F(3, 2), F(5, 2)], repeat=3):
        a, b, c = H
        for v in product(range(-2, 3), repeat=3):
            loss = norm(H, v) - norm(merge(H), merge(v))
            assert loss == (a * v[1] - b * v[0]) ** 2 / (4 * a * b * (a + b))
            zero += loss == 0
            n += 1

    # For the half-shape angular law the rotation recurrence implies
    # (beta_j + 1/2) M(beta+e_i) = (beta_i + 1/2) M(beta+e_j).
    def moment(v):
        return prod(F(2 * j + 1, 2) for z in v for j in range(z)) / prod(
            F(3 + 2 * j, 2) for j in range(sum(v))
        )

    for v in product(range(5), repeat=3):
        ratios = [
            moment(tuple(x + (k == i) for k, x in enumerate(v))) / moment(v)
            for i in range(3)
        ]
        assert sum(ratios) == 1
        assert all(r * (3 + 2 * sum(v)) == 1 + 2 * x for r, x in zip(ratios, v))
    return dict(directions=n, zero=zero, contents=5**3)


def generator():
    """Compare the Lie and radial formulas on monomials, divided by the input."""
    count = 0
    for masses in [(1, 1), (1, 3, 5), (2, 3, 4, 5)]:
        H = [F(z, 2) for z in masses]
        k, s = len(H), sum(H)
        p = [h / s for h in H]
        for alpha in product(range(4), repeat=k):
            d = sum(alpha)
            n = [2 * z for z in alpha]
            boosts = (1 + s) * sum(z * (z - 1) / h for z, h in zip(n, H)) + 2 * d
            rotations = sum(
                n[i] * (n[i] - 1) * H[j] / H[i]
                + n[j] * (n[j] - 1) * H[i] / H[j]
                - 2 * n[i] * n[j]
                - n[i]
                - n[j]
                for i, j in combinations(range(k), 2)
            )
            angular = 4 * (
                sum(a * (a - F(1, 2)) / u for a, u in zip(alpha, p))
                - d * (d + F(k, 2) - 1)
            )
            radial = (4 * (1 + s) * d * (d - 1) + (2 * k + 2 * (k + 1) * s) * d) / s
            assert rotations == angular and boosts - rotations == radial + angular / s
            count += 1
    return count


def run():
    return dict(
        sites=four_points(),
        transport=transport(),
        folds=fisher(),
        generator=generator(),
    )


if __name__ == "__main__":
    import json

    print(json.dumps(run(), indent=1))
