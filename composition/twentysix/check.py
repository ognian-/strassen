"""Independent replays of the offending pairs and the sampled spans."""

from .common import get, batch


def failures(inputs):
    for k, rows in get("matrix", inputs).items():
        for m, i, u, a, n, t, b, *v in rows:
            count, *pairs = v[t + b + 3 :]
            assert n == 63 and t == 6 and count * 6 == len(pairs)
            for x, y, l, h, j, w in zip(*[iter(pairs)] * 6):
                yield k, [m, i, u, x, i, y, l, h] + ([j, w] if h == 10 else [])
    for k, rows in get("outer", inputs).items():
        for m, n, z, plants, count, *v in rows:
            assert plants == 2 and count * 6 == len(v)
            for i, x, j, y, l, h in zip(*[iter(v)] * 6):
                yield k, [m, i, 0, x, j, y, l, h]


def run(times, inputs):
    jobs = list(failures(inputs))
    # Several requests per process keep host decoding out of the hot loop.
    grouped = {}
    for k, item in jobs:
        grouped.setdefault(k, []).append(item)
    chunks = [
        (k, sum(v[i : i + 48], []))
        for k, v in grouped.items()
        for i in range(0, len(v), 48)
    ]
    proof = batch("verify", chunks, times.setdefault("pairs", {}), 10)
    assert sum(map(len, proof.values())) == len(jobs)
    return dict(pairs=proof)
