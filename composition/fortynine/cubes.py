"""An exact polarization test, heat on two different Walsh levels."""

from fractions import Fraction as F
from itertools import combinations

from ..fortyeight.cubes import trial


def run(times, inputs):
    checks = [trial(4, k) for r in range(1, 4) for k in combinations(range(4), r)]
    x = (1, 1, 0, 0)
    pairs = []
    for z in (F(1), F(1, 2), F(1, 3)):
        for pin in range(3):
            coeff = ((1 + z * z) / 2) ** pin

            def gram(a, b):
                return (
                    coeff
                    * sum(u * v * z ** (2 * m) for u, v, m in zip(a, b, [1, 2, 1, 2]))
                    / 2
                )

            data = []
            for y in ((1, -1, 0, 0), (0, 0, 1, 1)):
                A, B = gram(x, x), gram(y, y)
                u = tuple(i + j for i, j in zip(x, y))
                C = (gram(u, u) - A - B) / 2
                D = A * B - C * C
                direct = (
                    coeff**2
                    * sum(
                        (x[i] * y[j] - x[j] * y[i]) ** 2
                        * z ** (2 * ([1, 2, 1, 2][i] + [1, 2, 1, 2][j]))
                        for i, j in combinations(range(4), 2)
                    )
                    / 4
                )
                assert D == direct
                data.append(list(map(str, (A, B, C, D))))
            assert data[0][:2] == data[1][:2] and (
                (data[0][-1] == data[1][-1]) == (z == 1)
            )
            pairs.append([str(z), pin, data])
    # E of the area of a heat plane, at two independent or one common Gamma clock.
    clocks = []
    for shape in (1, 2, 3):
        for m, n in ((0, 0), (0, 1), (1, 1), (1, 2)):
            shared = F(1, (1 + m + n) ** shape)
            product = F(1, ((1 + m) * (1 + n)) ** shape)
            assert (shared == product) == (m * n == 0)
            clocks.append([shape, m, n, str(shared), str(product)])
    return dict(pairs=pairs, clocks=clocks, checks=checks)
