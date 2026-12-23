"""Transfer one tariff-independent action. Charge the option to abstain."""

from ..fortyfive.quotes import run as generate


def run(times, inputs):
    train = [r for r in generate(times, inputs, True, False) if r[0] == 7]
    test = [
        t
        for offset in range(2, 8)
        for t in generate(times, inputs, True, True, offset=offset)
        if t[0] == 9
    ]
    assert {t[0] for t in test} == {9}

    def score(data, x, y):
        return [
            sum(r)
            for r in zip(
                *[
                    (a[x + 1][0] + b[y + 1][0], old, oracle)
                    for i, k, j, old, oracle, a, b in data
                ]
            )
        ]

    prices, x, y = min(
        (score(train, x, y), x, y)
        for x in range(16)
        for y in range(16)
        if (x ^ y).bit_count() <= 1
    )
    held = []
    for i in range(0, len(test), 16):
        rows = test[i : i + 16]
        cost, old, oracle = score(rows, x, y)
        held.append(
            [i, cost, old, oracle, 1 + (cost if prices[0] < prices[1] else old)]
        )
    return {
        "oracle": sum(t[4] for t in test),
        "direct": sum(t[3] for t in test),
        "action": [x, y],
        "train": prices,
        "held": held,
    }
