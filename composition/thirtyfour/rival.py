"""Simultaneously enforce every leaf to successor join through a given height."""

from ..thirtythree.rival import word, lift
from collections import Counter


def run(times, inputs):
    result = []
    for t in range(1, 12):
        bound = 6 * 3**t
        joint = []
        readings = []
        for sign in (-1, 1):
            pairs = []
            for x in range(3, bound, 6):
                a = word(x, sign, 2)
                y = lift(a[1], sign)
                b = word(y, sign, 1)
                assert a[1] == b[1]
                # The canonical partner minimizes both height and ordinary time.
                pairs.append((y, a[-1], b[-1], x))
            need = max(y for y, d, e, x in pairs)
            extra = 0
            while need >= bound * 3**extra:
                extra += 1
            clocks = Counter(max(d, e) for y, d, e, x in pairs)
            joint.append(
                [
                    sign,
                    extra,
                    max(pairs),
                    max(pairs, key=lambda q: max(q[1:3])),
                    sorted(clocks.items()),
                ]
            )
            modes = []
            for depth in sorted({min(t, 2), min(t, 4), min(t, 6)}):
                m = 3**depth
                # Both arguments must be paid for. A coarse relation can
                # constrain cell-constant colorings even at a fixed clock.
                modes.append(
                    sorted(
                        {
                            ((x // 6) % m, (y // 6) % m)
                            for y, d, e, x in pairs
                            if y < bound and max(d, e) <= 9
                        }
                    )
                )
            readings.append(modes)
        dif = []
        for a, b in zip(*readings):
            x, y = set(a), set(b)
            dif.append(
                [
                    len(x),
                    len(y),
                    len(x & y),
                    min(x - y, default=None),
                    min(y - x, default=None),
                ]
            )
        result.append([t, joint, dif])
    return result
