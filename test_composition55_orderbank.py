"""Fresh first principles schedule simulator and independent direct offer scan."""

from unittest import TestCase

import numpy as np

from composition.fiftyfive.orderbank import (
    LIFTS,
    build,
    literal,
    program,
    scenarios,
    variants,
)
from composition.fiftyfour.common import past


def prices(p, end, o, W):
    at = {x: i for i, x in enumerate(o)}
    data = []
    for i, x in enumerate(o):
        assert all(at[t] < i for t in p[x])
        living = [
            y for y in o[: i + 1] if y == x or y in end or any(y in p[z] for z in o[i:])
        ]
        data.append(W[living].sum(axis=0))
    return np.max(data, axis=0)


class Bank(TestCase):
    def test_pivot(self):
        for code, r in past(55, "orderbank").items():
            for keep, bank in r["bank"].items():
                p, e, _names, W = scenarios(
                    program(*build(LIFTS[code])), bool(int(keep))
                )
                for a, b, opts, sel, large, small in bank["results"][3][1]:
                    vectors = []
                    for idx, g, j in opts:
                        q, s, z = literal(p, e, r["orders"][idx], g, j)
                        vectors.append(prices(q, s, z, np.vstack((W, W[g]))))
                    result = vectors[0].copy()
                    result[sel] = vectors[-1][sel]
                    self.assertEqual(
                        [a, b, large, small],
                        [max(result[:44]), max(result[44:]), result[0], result[44]],
                    )

    def test_all_insertions(self):
        p = [set(), set(), {0, 1}, {2}, {1, 3}, {2, 4}, {4}]
        w = np.arange(21, dtype=np.int64).reshape(7, 3) + 1
        for e in ({5, 6}, {2, 5, 6}):
            for g, j, q in variants(p, e, list(range(7)), w):
                a, b, c = literal(p, e, list(range(7)), g, j)
                self.assertEqual(
                    q.tolist(), prices(a, b, c, np.vstack((w, w[g]))).tolist()
                )
