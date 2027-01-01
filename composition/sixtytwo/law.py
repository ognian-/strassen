"""At first angular contact compute the entire relation, then price the hint."""

from fractions import Fraction as Q

from ._write import emit
from .angular import angles, cmp, first, fits, negative, product


def contact(p):
    best = first(p, p, "change", True)["cosine"]
    ordered = angles(p, p)
    n = len(ordered)
    regions = []
    for i, (l, _) in enumerate(ordered):
        graph = [0] * 10
        for j in range(i, i + n):
            r, g = ordered[j % n]
            width = product(r if j < n else negative(r), l)[:2]
            if cmp(width, best) < 0:
                break
            graph = [a | b for a, b in zip(graph, g)]
        poly = fits(graph, "change", polygon=True)
        if poly:
            regions.append([i, poly])
    peak = (0, Q(1, 2)) if p == 13 else (Q(1, 4), Q(5, 8))

    def inside(x, y):
        return 0 <= x <= y <= 1 and y * 2 <= 1 + x and (p == 13 or 2 * y <= 5 * x)

    assert any(all(z in v for z in [(0, 0), peak, (1, 1)]) for i, v in regions)
    assert all(inside(x, y) for i, v in regions for x, y in v)

    prices = []
    for k in range(1, 65):
        colors = []
        for i in range(k + 1):
            forbidden = {c for j, c in enumerate(colors) if inside(Q(j, k), Q(i, k))}
            colors.append(next(n for n in range(i + 1) if n not in forbidden))
        bound = 1 + max(
            min(3 * i // 2, (k - i) // 2) if p == 37 else (k - i) // 2
            for i in range(k + 1)
        )
        assert max(colors) + 1 == bound
        prices.append(bound)
    return {
        "polygons": [[i, [[str(x), str(y)] for x, y in v]] for i, v in regions],
        "prices": prices,
    }


def run():
    return {str(p): contact(p) for p in (13, 37)}


if __name__ == "__main__":
    emit(run)
