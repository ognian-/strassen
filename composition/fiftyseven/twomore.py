"""Two further full raw witnesses after truncated class tests."""

from ..fiftysix import switchdegree as sd
from .markcarry import gap, projected

W = {
    21: [
        734633,
        954689,
        430401,
        31105,
        126233,
        8193,
        16177,
        14241,
        1443,
        111,
        85,
        609,
        249,
        129,
        5,
        1,
        5,
        3,
        1,
        1,
        1,
    ],
    22: [
        3525313,
        734633,
        954689,
        4107,
        40783,
        4839,
        59869,
        2597,
        2731,
        3465,
        3617,
        479,
        517,
        195,
        195,
        3,
        47,
        5,
        1,
        1,
        1,
        1,
    ],
}


def run(times, inputs):
    result = []
    for k, w in W.items():
        u = sd.trace(1, 2, k)
        choices = [sd.options(k - i, u)[x] for i, x in enumerate(w)]
        assert all(x in t for x, t in zip(w, projected(k, k), strict=True))
        out = sd.ordinary(w)
        assert out == [k - gap(k)] * 2
        result.append([k, out, choices, w])
    return result
