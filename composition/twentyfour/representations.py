"""An unscaled parity difference, a one-record witness and the full price ray."""

from collections import Counter
from fractions import Fraction
from string import ascii_lowercase

from ..twentythree.representations import cube, j, optimal, price
from .common import get


def row(k):
    q = list(j.p.point(0, 0, 11))
    for h in j.indices(k):
        q[ascii_lowercase.index("gfvibstw"[h])] += 1
    return q


def evaluate(mode, tests, data):
    prefix = tests[:-1]
    orders = [prefix + t for t in [[0, 10], [10, 0]]]

    def delta(w):
        return price(data, mode, w, orders[0]) - price(data, mode, w, orders[1])

    a, b = delta({0: 1}), -delta({128: 1})
    assert 0 < a < b
    bias = b // a + 1
    # Compare every order. Extra labels after Q11 are free.
    parity = [
        Counter(i for i in range(256) if i.bit_count() % 2 == k) for k in range(2)
    ]
    base = Counter({0: bias})
    # Singleton prefix rows at a fixed common scale, independent of the ray.
    # A geometric staircase makes the early tests cheap to force.
    for i in range(7):
        base[1 << i] = (bias + 256) * 64 ** (7 - i)
    histories = [h + base for h in parity]
    assert [delta(h) for h in histories] == [(bias + 1) * a, bias * a - b]
    crossings = []
    rays = []
    for h in histories:
        lines = []
        for order in orders:
            intercept = price(data, mode, h, order)
            slope = price(data, mode, h + Counter({128: 1}), order) - intercept
            lines.append([intercept, slope])
        rays.append(lines)
        crossings.append(Fraction(delta(h), b))
    assert 0 < crossings[1] < 1 < crossings[0] < 2
    probes = sorted({Fraction(0), Fraction(1), Fraction(2), *crossings})
    record = []
    # Multiplication by the common denominator is only for rational interpolation checks.
    for t in probes:
        n, d = t.numerator, t.denominator
        pair = [
            Counter({i: x * d for i, x in h.items()}) + Counter({128: n})
            for h in histories
        ]
        opt = [optimal(data, mode, h) for h in pair]
        joint = optimal(data, mode, pair[0] + pair[1])
        menus = []
        for idx, (r, h) in enumerate(zip(opt, pair)):
            values = [a * d + b * n for a, b in rays[idx]]
            assert values == [price(data, mode, h, o) for o in orders]
            assert min(values) == r[0], (mode, t, r, values)
            menus.append([i for i, v in enumerate(values) if v == r[0]])
        gap = joint[0] - sum(x[0] for x in opt)
        assert bool(gap) == (crossings[1] < t < crossings[0])
        if not t:
            assert opt[0] == opt[1]
        record.append(dict(t=str(t), menus=menus, individual=opt, joint=joint, gap=gap))
    stats = []
    for h in [*histories, Counter({128: 1})]:

        def bits(k):
            return sum(max(1, v.bit_length()) for v in row(k))

        stats.append(
            [
                len(h),
                sum(h.values()),
                sum(v * bits(k) for k, v in h.items()),
                sum(8 + v.bit_length() for v in h.values()),
                sum(v.bit_length() for v in h.values()),
            ]
        )
    old = get("representations")["cases"][str(mode)]
    threshold = (old["bias"] * a - b) * old["repeat"] // b + 1
    assert old["first"] >= 8 and old["repeat"] == 2 * b
    return dict(
        a=a,
        b=b,
        bias=bias,
        base=sorted(base.items()),
        record=record,
        profiles=stats,
        rays=rays,
        # No other cube row decreases this particular fixed comparison.
        old_minimum=threshold,
        old_center=dict(old["future"])[128],
        solves=3 * len(probes),
        test_charges=len(data[mode][0]),
    )


def run(times, inputs):
    t, data = cube()
    return {m: evaluate(m, t, data) for m in [2, 3]}
