"""A three-panel construction with two more sites per panel."""

from ..fortyseven.common import get
from . import sevenbank, threefold

REQUIRES = ("symfaces", "threefold", "sevenbank")


def proposal():
    first = [
        *range(1, 37),
        *range(50, 85),
        *range(99, 108),
        *range(111, 115),
        122,
        123,
        132,
        133,
        134,
        148,
        149,
        150,
        152,
        153,
        *range(197, 206),
        211,
        212,
        220,
        221,
        246,
        247,
        248,
    ]
    assert len(set(first)) == len(first) == 110
    return threefold.bank(7, first)


def finish(data, inputs):
    result = data["results"]
    assert result[:3] == get("sevenbank", inputs)[1]["results"]
    extra = result[3]
    assert extra["both"]["tables"][-1] == extra["both"]["walks"][-1] == 0
    return extra


def run(times, inputs):
    [data] = sevenbank.replay(inputs, [proposal()])
    return finish(data, inputs)
