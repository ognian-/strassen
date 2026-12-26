"""Independent finite-game replay of the analytic serial prices."""

from collections import Counter
from random import Random

from ..fiftythree._serial import compose, graph
from ._markeval import evaluator, scan
from ._tariff import case
from ._trinity import tariffs


def tariffs_at(i, n):
    # All arithmetic is integral after scaling, including the witness family.
    r = Random(3447 + i)
    for P, d, U in tariffs():
        yield (*P, d, U)
    U = 300 * (3 * i + 1) * i * (i + 1)
    for d in (U // (i + 1), U // i, 3 * U // (3 * i + 1)):
        for y in range(d - 1, d + 2):
            for q in (
                0,
                1,
                U // (3 * i + 1) - 1,
                U // (3 * i + 1),
                U // (3 * i + 1) + 1,
            ):
                yield (16 * U + q, 10 * U + 2 * q, 12 * U, y, U)
    if i == 3:
        for d in range(30, 41):
            for t in range(1 + min((4 * d - 120) // 2, 120 - 3 * d)):
                yield (16 * 120 + t, 10 * 120 + 2 * t, 12 * 120, d, 120)
    U = 300
    for _ in range(n):
        for k in range(5):
            if k == 0:
                p = r.randrange(16 * U + 1)
                u, v = r.randrange(13 * U), r.randrange(13 * U)
                d = r.randrange(30 * U)
            elif k == 1:
                p = 16 * U + r.randrange(1, U)
                u, v = r.randrange(8 * U, 12 * U), r.randrange(9 * U, 13 * U)
                d = r.randrange(1, U // i + 1)
            elif k == 2:
                p = 16 * U + r.randrange(1, 30 * U)
                u, v = r.randrange(p - 5 * U), r.randrange(p - 4 * U + 1)
                d = r.randrange(1, 2 * p)
            elif k == 3:
                p = 16 * U + r.randrange(1, 201)
                u = r.randrange(p - 5 * U)
                v = p - 4 * U + r.randrange(1, r.choice((U, 9 * U, 10 * i * U)))
                d = r.randrange(p - 16 * U + 1, r.choice((U, 3 * U, 11 * U)))
            else:
                p = r.choice([50 * U // 3, 17 * U, 17 * U + 1, 19 * U, 34 * U])
                u, v = r.randrange(p - 5 * U), r.randrange(p - 4 * U + 1)
                d = r.choice(
                    [p - 9 * U + j for j in [-1, 0, 1]]
                    + [7 * U, 7 * U + 1, r.randrange(2 * p)]
                )
            yield (p, u, v, d, U)


def run(times, inputs):
    result = []
    with evaluator() as path:
        for i in range(1, 6):
            n = 2400 if i <= 3 else 1600 if i == 4 else 500
            L = sorted(set(tariffs_at(i, n)))
            V = scan(path, i, L)
            counts = Counter()
            sample = {}
            largest = []
            for row, (S, H, prices) in zip(L, V, strict=True):
                p, u, v, d, U = row
                key, values = case(i, (p, u, v), d, U)
                if key == "common":
                    assert S == H
                else:
                    assert [S, H] == values, (i, row, key, (S, H), values)
                assert 0 <= (3 * i + 1) * (H - S) <= U
                if U == (H - S) * (3 * i + 1):
                    largest.append([row, S, H])
                k = (key, len(prices), int(H > S))
                counts[k] += 1
                if k not in sample:
                    _, s, h, c = compose(
                        graph(i, True), graph(0, True), (p, u, v), d, unit=U
                    )
                    assert s[-1] == S and h[-1] == H and prices == [x[-1] for x in c]
                    sample[k] = [row, S, H, prices]
            assert largest
            result.append(
                [
                    i,
                    len(graph(i, True)[0]),
                    len(L),
                    [[k, counts[k], v] for k, v in sorted(sample.items())],
                    largest,
                ]
            )
    return result
