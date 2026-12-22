from ..thirtythree import marks
from .common import get


def run(times, inputs):
    result = marks.run(times, inputs, True)
    for (i, d, f, _, _, strategies), (j, e, g, bounds) in zip(
        result, get("marks"), strict=True
    ):
        assert (i, d, f) == (j, e, g)
        assert all(
            lo <= x <= hi
            for (x, *_), (lo, hi, _) in zip(strategies, bounds, strict=True)
        )
    return result
