"""Sharp price of repairing a binary first answer on the 440-start population."""

from itertools import product

from ..fortyseven.common import get

REQUIRES = ("latereward",)


def losses(population):
    costs = [c for c, n in population for _ in range(n)]
    words = tuple(product((0, 1), repeat=2))

    def row(c, word):
        p = [max(0, g) - g * x for g, x in zip((18 - c, 20 - c), word, strict=True)]
        return sum(p), max(p)

    out = []
    for j in (0, 1):
        matrix = [[row(c, w)[j] for c in costs] for w in words]
        floor = min(
            sum(map(min, zip(a, b, strict=True))) for a, b in product(matrix, repeat=2)
        )
        pure = max(a.count(0) for a in matrix)
        k = len(costs) - pure
        # Even with arbitrary choice of k members receiving perfect service,
        # the remaining members must use just one response word.
        partial = []
        for r in range(k + 1):
            price = min(sum(sorted(a)[: len(costs) - r]) for a in matrix)
            assert price >= k - r
            partial.append(price)
        assert k == sum(c >= 19 for c in costs) and floor == sum(c == 19 for c in costs)
        gains = []
        for uses in (1, 2, 3, 16, 32, 33, 64, 128):
            for fee in (1, 2):
                lower = min(
                    floor * uses, min(uses * p + fee * r for r, p in enumerate(partial))
                )
                assert lower == min(floor * uses, k * fee)
                gains.append([uses, fee, lower])
        out.append([floor, k, partial, gains])
    return out


def run(times, inputs):
    z = get("latereward", inputs)
    result = losses(z["population"])
    return {"known": result[0], "individual": result[1]}
