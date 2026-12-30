"""Density-dependent pay per poll and pay per positive tariffs."""

from fractions import Fraction as Q

from ..fiftyfive.changebill import D, L


def run():
    # Vertex checks of the affine control regions.
    vertices = [(0, 0), (Q(2, 3), 0), (Q(3, 7), Q(12, 7)), (Q(1, 2), Q(3, 2))]
    proofs = []
    for t, h in vertices:
        a = 9 * t
        assert h >= 0 and h <= min(4 * t, 6 - a, (9 - a) / 3)
        assert 3 * a + 9 + h >= 4 * (a + h)
        assert 13 * t >= a + h and 6 >= a + h
        raw = []
        for start in (2, 4):
            for dest, cost in ((4, 0), (2, 1)):
                vec = []
                for x in range(15):
                    if x == 5:
                        continue
                    p = t * int(D[start, x]) + int(L[cost, x, dest])
                    if start != dest:
                        assert p >= a
                    if dest == 4 and x != 4:
                        assert p >= a + h
                    if dest == 2 and x == 4:
                        assert p == 9 + (start == 2) * a
                    vec.append(str(p))
                raw.append([start, dest, vec])
        proofs.append([str(t), str(h), raw])

    # Exact on the two-state locked subgame. Any common request b is
    # ignored here. It adds no cost to the stated upper policies.
    def finite(t, h, pos):
        a = 9 * t
        N = 12
        old = [[(0, 0) for _ in range(N + 1)]][0]
        rows = []
        for n in range(1, N + 1):
            new = []
            for l in range(N + 1):
                y = old[l][0]
                z = old[l - 1][1] if l else -10000
                unpaid0 = max(y, 9 + z)
                unpaid1 = max(8 + y, z)
                early0 = a + unpaid1
                early1 = a + unpaid0
                paid0 = max(y + (0 if pos else h), z + a + h)
                paid1 = max(y + a + (0 if pos else h), z + h)
                val = (min(unpaid0, early0, paid0), min(unpaid1, early1, paid1))
                new.append(val)
                bound = (
                    min((2 * a + h) * l, (a + h / 2) * n)
                    if pos
                    else min((9 + a) * l, 2 * a * l + h * n, (a + h) * n)
                )
                assert abs(val[0] - bound) <= 4 * (a + h)
            old = new
            if n in (6, 9, 12):
                rows.append(
                    [
                        n,
                        [
                            [l, str(new[l][0])]
                            for l in sorted({0, n // 9, n // 5, n // 2, n})
                        ],
                    ]
                )
        return rows

    return {
        "vertices": proofs,
        "finite": [
            [str(t), str(h), k, finite(t, h, k)]
            for t, h in (
                (Q(1, 2), Q(1, 2)),
                (Q(1, 3), Q(1)),
                (Q(3, 7), Q(12, 7)),
                (Q(1, 2), Q(3, 2)),
            )
            for k in (0, 1)
        ],
    }
