from ..thirtythree.marks import run as legacy
from .common import get, past


def run(times, inputs):
    result = legacy(times, inputs, 2)
    for (i, d, f, u, v, A), (_, _, _, _, _, B), (_, _, _, C) in zip(
        result, get("marks"), past(34, "marks"), strict=True
    ):
        assert all(t[0] <= a[0] <= b[0] for a, b, t in zip(A, B, C, strict=True))
    return result
