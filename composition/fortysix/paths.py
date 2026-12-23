"""Price lists of two or three destinations under the same prefix rule."""

from ..fortyfive.paths import p, price


def run(times, inputs):
    assert len(p.HORIZONS) == 3
    return dict(two=price(2), three=price(3))
