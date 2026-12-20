"""Signed Walsh table readings from strictly positive two-band restrictions."""

import json
from itertools import product
from math import comb, lcm

from .. import frontier_pilot as pilot
from .clocks import M, linear, polynomials

D = range(16)
SIGNS = list(product((1, -1), repeat=2))
SCALE = 10**14


def lift():
    # Build every restriction from the original observations, with no use
    # of the pilot spectra to supply the entries of the signed table.
    u = pilot.u
    bases = [
        898,
        7047,
        904,
        922,
        1037,
        7282,
        1291,
        1071,
        1038,
        19419,
        1288,
        1068,
        1124,
        7215,
        1127,
        1136,
    ]
    loops = next(c["loops"] for c in u.charts() if c["centre"] == 1282529)
    rows = [u.observe(loops, b)[0] for b in bases]
    v = []
    for m in range(1 << 16):
        keys = [rows[i] for i in pilot.indices(m)]
        a = len(pilot.basis([u.parity(r) for r in keys]))
        b = len(u.flags(u.reduce_flags(keys, depth=2))[-1])
        v.append((1 << (len(loops) - a)) - (1 << (len(loops) - b)))
    full = u.zeta(u.coefficients(v))
    base = 1 << (len(loops) - 12)
    masks = [sum((s >> i & 1) << (4 * i + 3) for i in range(4)) for s in D]
    vectors = []
    for i in range(4):
        m = 0x7777 | masks[1 << i]
        band = [full[m | mask] for mask in masks]
        assert all(abs(q) == base for q in band)
        signals = []
        for k in range(1, 16):
            plus, minus = [
                sum(
                    value * (2 + eps * (-1) ** ((j & k).bit_count()))
                    for j, value in enumerate(band)
                )
                for eps in (1, -1)
            ]
            if plus != minus:
                signals.append([k, plus, minus])
        assert signals == [[15 ^ (1 << i), 16 * base, -16 * base]]
        vectors.append([v // base for v in band])
    return dict(
        bases=bases,
        scale=base,
        table=vectors,
        support=[15 ^ (1 << i) for i in range(4)],
    )


def apply(p, j):
    return sum((j >> i & 1) << p[i] for i in range(4))


def shifts():
    result = [[apply([(i + k) % 4 for i in range(4)], j) for j in D] for k in range(4)]
    for i, j in product(range(4), repeat=2):
        assert [result[i][k] for k in result[j]] == result[(i + j) % 4]
    # Replace the second power by a conjugate. All inverse identities and
    # traces survive, but the transports no longer form the given action.
    mixed = result.copy()
    p = [apply([1, 0, 2, 3], j) for j in D]
    mixed[2] = [p[result[2][p[j]]] for j in D]
    return [result, mixed]


def read(bands, moments, transport):
    polys = polynomials(28, 24, 1)
    totals = [sum(p) for p in polys]
    den = lcm(*(x * comb(4, j) for x in totals for j in range(5)))
    weights = [
        [p[m.bit_count()] * (den // (tot * comb(4, m.bit_count()))) for m in D]
        for p, tot in zip(polys, totals)
    ]

    def dot(u, v, perm, coef):
        result = [0] * 5
        for m in D:
            result[m.bit_count()] += u[m] * v[perm[m]] * coef[m]
        return result

    def certify(rows):
        bounds = [linear(row, moments) for row in rows]
        idx = min(range(4), key=lambda j: bounds[j][1])
        assert all(j == idx or bounds[j][0] > bounds[idx][1] for j in range(4))
        return idx

    def interval(p):
        a, b = linear(p, moments)
        return [a * SCALE // (4 * den * M), b * SCALE // (4 * den * M) + 1]

    def positive(u, s):
        return [2 + s * z for z in u]

    ones = [1] * 16
    anchor = [dot(ones, ones, transport[0], w) for w in weights]
    fixed = certify(anchor)
    cases = []
    for i, j, k in product(range(4), repeat=3):
        u, v = bands[i], bands[j]
        perm = transport[k]
        inv = transport[-k % 4]
        assert [inv[m] for m in perm] == list(D)
        corners = []
        for s, t in SIGNS:
            a, b = positive(u, s), positive(v, t)
            assert sum(a) == sum(b) == 32 and min(a + b) > 0
            values = [dot(a, b, perm, w) for w in weights]
            assert values == [dot(b, a, inv, w) for w in weights]
            corners.append(values)
        winners = list(map(certify, corners))

        def signed(ids):
            return [
                sum(s * t * c[d][a] for (s, t), c, d in zip(SIGNS, corners, ids))
                for a in range(5)
            ]

        observed = signed([fixed] * 4)
        for h, w in enumerate(weights):
            assert signed([h] * 4) == [4 * z for z in dot(u, v, perm, w)]
            assert [sum(c[h][a] for c in corners) for a in range(5)] == [
                16 * z for z in anchor[h]
            ]
        switched = signed(winners)
        error = [a - b for a, b in zip(switched, observed)]
        er = interval(error)
        assert not any(error) or er[0] > 0 or er[1] < 0
        cases.append([i, j, k, winners, observed, switched, interval(observed), er])
    # Intersections of the three positive-sign regions under exactly the
    # same law. Count the repeated condition once at the common intersection.
    masks = [sum((bands[i][m] > 0) << i for i in range(3)) for m in D]
    bins = [[int(b.bit_count() == k) for b in masks] for k in range(4)]
    union = dot([int(b != 0) for b in masks], ones, transport[0], weights[fixed])
    partial = dot(
        [int(b.bit_count() - comb(b.bit_count(), 2)) for b in masks],
        ones,
        transport[0],
        weights[fixed],
    )
    overlap = dot(bins[3], ones, transport[0], weights[fixed])
    assert [a - b for a, b in zip(union, partial)] == overlap
    return dict(
        denominator=den,
        fixed=fixed,
        anchor=anchor,
        cases=cases,
        switches=sum(any(c != fixed for c in r[3]) for r in cases),
        failures=sum(r[4] != r[5] for r in cases),
        counts=[sum(b) for b in bins],
        union=union,
        pairs=partial,
        triple=overlap,
    )


def run(times, inputs):
    panel = lift()
    moments = json.loads((inputs / "clocks.json").read_text())["bounds"]["tail"][
        "moments"
    ]
    systems = shifts()
    traces = [[sum(i == j for i, j in enumerate(v)) for v in sys] for sys in systems]
    assert traces[0] == traces[1]
    data = [read(panel["table"], moments, s) for s in systems]
    differences = [
        r[:3] for r, t in zip(data[0]["cases"], data[1]["cases"]) if r[4] != t[4]
    ]
    assert differences
    return dict(
        panel=panel,
        transport=systems,
        traces=traces,
        modes=data,
        differences=differences,
    )
