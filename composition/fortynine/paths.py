"""Price a short horizon code with independent second-stage service tariffs."""

from itertools import permutations

from ..fortyeight.paths import p, price


def run(times, inputs):
    log = []
    for perm in permutations(p.HORIZONS):
        rows = []
        for i in range(3):
            rows.append(
                [a[0] for _, _, a, b in price([i], prices=dict(zip(p.HORIZONS, perm)))]
            )
        adaptive = [
            a[0] for _, _, a, b in price(range(3), prices=dict(zip(p.HORIZONS, perm)))
        ]
        log.append(
            [perm, rows, adaptive, [i for i, t in enumerate(rows) if t == adaptive]]
        )
    return log
