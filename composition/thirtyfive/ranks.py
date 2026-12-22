from ..thirtyfour.ranks import close
from .common import get


def run(times, inputs):
    return [
        [v, [close(v, a, b, True) for a, b in [(4, 5), (4, 6), (5, 5)]]]
        for v, q in get("ranks")
    ]
