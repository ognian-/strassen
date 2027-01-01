"""A sharp common purchase date for the first order-six sign split."""

from fractions import Fraction as Q

from ..sixty import broken as b
from .calibrations import save

SEED = [
    [0, 0, 563436945894, 826159069430, 844158437818, 0, -536093771518, 0],
    [
        504955002627,
        751372499630,
        24608030350,
        424092274114,
        611324856195,
        551097851278,
        -462845876943,
        -329160709551,
    ],
    [826159069430, 563436945894, 0, 0, 0, -536093771518, 0, 844158437818],
    [
        424092274114,
        24608030350,
        751372499630,
        504955002627,
        -329160709551,
        -462845876943,
        551097851278,
        611324856195,
    ],
    [
        209977344868,
        828160850187,
        -189419833204,
        483920703886,
        -535416411284,
        -534254275120,
        498145623075,
        423972374401,
    ],
    [
        -80985832563,
        -259978181929,
        458389273141,
        846009405453,
        -756885491265,
        265478146986,
        574761155053,
        -162158321491,
    ],
    [
        -386159751315,
        523615296832,
        -153099817635,
        743819946780,
        503266212427,
        524480254642,
        -509904470605,
        -460044576945,
    ],
]


def factors(sign):
    result = []
    for j, u in enumerate(SEED):
        a, b = [tuple(Q(11 * x, 10**12) for x in v) for v in (u[:4], u[4:])]
        if j >= 4 and sign < 0:
            a, b = a[::-1], b[::-1]
        assert max(map(abs, a + b)) < 11
        result.append((a, b))
    return result


def buy(sign):
    return b.purchase(b.I, b.I) + [b.apply(x, y) for x, y in factors(sign)]


def run():
    assert buy(-1)[:11] == buy(1)[:11]
    receipts = []
    for sign in (-1, 1):
        for t in (Q(1, 1000), Q(11, 10000), Q(3, 2500)):
            W = b.testing(6, t, sign)
            for k in (0, 1, 2):
                out = b.receipt(6, buy(sign)[: 12 + k], W, 12, k, False)
                receipts.append([sign, str(t), out])
    hidden = Q(1000001, 10**9)
    assert Q(1, 10**6) / hidden**2 + Q(6, 8 * 10**6) < 1
    return {"factors_1e12_over_11": SEED, "cases": receipts, "lower": str(hidden)}


if __name__ == "__main__":
    save(run())
