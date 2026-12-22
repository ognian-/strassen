"""Three distinct tests. Infinitesimal loss, a marked readout and frame angles."""

from fractions import Fraction as F
from itertools import product
from ..killing_pilot import generator
from .metric import primitive
from .common import get


def folds():
    rows = []
    for a, b, c in product(range(1, 8, 2), repeat=3):
        x, y, z = F(a, 2), F(b, 2), F(c, 2)
        s = x + y + z
        for u, v in [(1, 0), (0, 1), (x / (x + y), y / (x + y)), (x, y)]:
            # Comparing the squared affinity terms avoids cancellation.
            X = (x + y) * (x + y + u + v) - x * (x + u) - y * (y + v)
            gap = X * X - 4 * x * y * (x + u) * (y + v)
            assert gap == (x * v - y * u) ** 2
            loss = gap / (4 * x * y * (x + y))
            assert (loss == 0) == (x / (x + y) == (x + u) / (x + y + u + v))
            rows.append(
                [
                    a,
                    b,
                    c,
                    str(u),
                    str(v),
                    str(loss),
                    str((x + y) / s),
                    str((x + u) / (s + u + v)),
                ]
            )
    # B and D have the same total. A single named letter distinguishes
    # their full urns. A and C even agree on the first named read.
    histories = []
    for a, b in [(1, 1), (3, 1), (3, 3), (1, 3)]:
        s = F(a + b, 2)
        p = F(a, a + b)
        angular = [
            4 * (F(1, 2) - p) / s,
            4 * (2 * p * (1 - p) + 2 * p * (F(1, 2) - p)) / s,
        ]
        histories.append(
            [a, b, str(p), str((F(a, 2) + 1) / (s + 1)), list(map(str, angular))]
        )
    assert histories[0][2] == histories[2][2] and histories[0][3] != histories[2][3]
    return rows, histories


def marked(inputs):
    log = []
    traces = get("smooth", inputs)["global_scale"][-1]
    for depth, state, other, word in traces:
        if depth != 1:
            continue
        for j, k in [(state, other), (other, state)]:
            # Embed the observed integer gaps as log_2 scores with
            # marked points (2^g-1,1), using (0,1) as the zero action.
            g = word[0][1 if j == state else 2]
            x, y = 2**g - 1, 1
            base = x + y
            diff = [F(1, base) - 1, F(0), F(x * x - y * y + 2 * x * y, base) + 1]
            assert ((base + 1) * 1 != 2 * base) == bool(diff[0])
            assert F(2 * base, 2) == base
            # w -> w/(1-e w). Compare exact ratios at rational e.
            e = F(1, 4 * base)

            def read(x, y):
                return (x - e * (x * x + y * y) + y) / ((1 - e * x) ** 2 + (e * y) ** 2)

            ratio = read(x, y) / read(0, 1)
            assert (ratio != base) == bool(diff[2])
            jp, jd, jq = -1, -x, -(x * x + 1)
            assert jp * jq - jd * jd == 1
            log.append([j, g, base, list(map(str, diff)), str(ratio)])
    return log


def run(times, inputs):
    from mpmath import iv as I

    prev = I.dps
    logs = []
    try:
        I.dps = 70
        for a, b in product([1, 3, 7, 17, 31], [1, 2, 6, 12]):
            h = I.sqrt(I.mpf(a) / 2)
            x = I.sqrt(I.mpf(b) / 2)
            y = x + I.mpf(2) ** -40
            step = primitive(I, h, y) - primitive(I, h, x)
            reverse = primitive(I, h, x) - primitive(I, h, y)

            def slope(z):
                return h / (1 + I.sqrt(1 + h * h + z * z))

            assert (y - x) * slope(y) < step and step < (y - x) * slope(x)
            assert 0 in step + reverse and step > 0
            logs.append([a, b, str(step)])
    finally:
        I.dps = prev
    rows, clocks = folds()
    return dict(
        control=generator(),
        updates=rows,
        clocks=clocks,
        marked=marked(inputs),
        tiny=logs,
    )
