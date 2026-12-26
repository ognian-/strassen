"""Stress the transitions around p=17 and each mixed peak in the expensive-column region."""

from collections import Counter
from random import Random

from ._dear import light, prices
from ._markeval import evaluator, scan
from ._tariff import case


def trials(i):
    U = 120
    r = Random(6012 + i)
    L = set()

    def put(p, d, w):
        if w <= 0:
            return
        x = r.choice([9 * U, p + 4 * U - 1, r.randrange(9 * U, p + 4 * U)])
        L.add((p, x - 9 * U, p - 4 * U + w, d, U))

    for t in (
        80,
        81,
        90,
        100,
        106,
        110,
        115,
        119,
        120,
        121,
        239,
        240,
        241,
        4 * U,
        9 * U,
        15 * U,
    ):
        p = 16 * U + t
        for d in (
            min(t, U) + 1,
            2 * U,
            3 * U,
            5 * U,
            p - 9 * U - 1,
            p - 9 * U,
            p - 9 * U + 1,
            p + 1,
            3 * p,
        ):
            for m in range(i + 1):
                k = r.randrange(i // 2 + 1)
                # Compare the truncated pair duel against both row and column charges.
                V = (2 * p - 25 * U) * i - m * (p - 8 * U) - p * k
                for a in (
                    i * (U + d) - k * min(t, U) + m * (U - t),
                    V - k * t + i * (U - t),
                    max(0, i * min(d, p - 9 * U) + i * t + m * (U - t))
                    - (8 * m - 7 * i) * U,
                    (25 * i) * U + p + i * d - (18 * i + 9 + 8 * m) * U,
                ):
                    for change in (-1, 0, 1):
                        put(p, d, a + change)
    for _ in range(4000):
        p = r.randrange(16 * U + 1, r.choice((17 * U, 18 * U, 28 * U, 56 * U)))
        d = r.randrange(min(U, p - 16 * U) + 1, r.choice((8 * U, 50 * U)))
        put(p, d, r.randrange(1, i * r.choice((3 * U, 10 * U, 50 * U))))
    L = sorted(L)
    if i >= 4:
        L = sorted(r.sample(L, {4: 8500, 5: 2400, 6: 275}[i]))
    if i == 4:
        L.append((2026, 0, 2026 - 4 * U + 840, 108, U))
    return L


def run(times, inputs):
    result = []
    with evaluator() as path:
        for i in range(1, 7):
            L = trials(i)
            vals = scan(path, i, L)
            freq = Counter()
            sample = {}
            improved = []
            for row, (S, H, _) in zip(L, vals, strict=True):
                p, u, v, d, U = row
                w = v + 4 * U - p
                key, V = case(i, (p, u, v), d, U)
                assert [S, H] == V and S == H, (i, row, S, H, key, V)
                if p >= 17 * U:
                    strategies = list(prices(i, p, w, d, U))
                    base = 30 * U + p
                else:
                    strategies = list(light(i, p, w, d, U))
                    base = (25 * i + 13) * U + 3 * p
                W = min(max(t) for _, t in strategies)
                assert W + base == S
                winners = [str(m) for m, T in strategies if max(T) == W]
                k = (key, winners[0], int(len(winners) > 1))
                freq[k] += 1
                if k not in sample:
                    sample[k] = [row, S, winners]
                if key == "flexible" and "0" not in winners:
                    improved.append([max(strategies[0][1]) - W, row, W, winners])
            result.append(
                [
                    i,
                    len(L),
                    [[k, freq[k], sample[k]] for k in sorted(freq)],
                    len(improved),
                    max(improved, default=[]),
                ]
            )
    return result
