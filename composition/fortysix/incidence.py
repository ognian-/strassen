"""One fixed pair of actions per tariff, with a different generator for transfer."""

from ..fortyfive.quotes import run as price


def run(times, inputs):
    A, B = [price(times, inputs, True, t) for t in (False, True)]
    result = []
    for f in range(4):
        for r in range(4):

            def evaluate(rows, x, y):
                bills = [
                    (a[x + 1][0] + b[y + 1][0], old, oracle)
                    for i, k, j, old, oracle, a, b in rows
                    if (k, j) == (f, r)
                ]
                return [len(bills), *map(sum, zip(*bills))]

            data, x, y = min(
                (evaluate(A, x, y), x, y)
                for x in range(16)
                for y in range(16)
                if (x ^ y).bit_count() <= 1
            )
            result.append([f, r, x, y, data, evaluate(B, x, y)])
    return result
