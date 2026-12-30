"""Asymmetric products on the hidden translate of the 30-clock."""

from ..fiftyseven.nivenclock import E, U, base, mirror, mul


def record(n, weights):
    rows = []
    for s in range(30):
        row = []
        for j in range(30):
            t = E
            for a, k in zip(U, weights, strict=True):
                x = base()[n][mirror(30, s + j * a)]
                for _ in range(k):
                    t = mul(t, x)
            row.append(t)
        rows.append(row)
    return rows


def differences(weights):
    # Galois action fixes the first stride at one.
    a = record(21, weights)
    b = record(22, weights)
    rows = {}
    for s in range(30):
        for v in range(30):
            for g in U:
                m = sum(
                    1 << j
                    for j in range(30)
                    if a[s][(j + 1) % 30] != b[v][(j + 1) * g % 30]
                )
                rows.setdefault(m, (s, v, g))
    minimal = {}
    for m in sorted(rows, key=lambda j: (j.bit_count(), j)):
        if not any(k & m == k for k in minimal):
            minimal[m] = rows[m]
    return minimal


def study(weights):
    data = differences(weights)
    first = []
    for h in range(1, 7):
        for t in range(1, 181):
            scores = {
                m: (t // 30) * m.bit_count() + (m & ((1 << (t % 30)) - 1)).bit_count()
                for m in data
            }
            if min(scores.values()) >= h:
                break
        witness = next(m for m in data if scores[m] == h and m & (1 << ((t - 1) % 30)))
        assert scores[witness] == h and witness & (1 << ((t - 1) % 30))
        first.append([h, t, data[witness]])
    return {
        "weights": weights,
        "total_taps": sum(weights),
        "minimal_differences": len(data),
        "period_distance": min(m.bit_count() for m in data),
        "earliest": first,
    }


def run(times, inputs):
    result = []
    for weights in [
        (1,) * 8,
        (1, 1, 1, 1, 0, 0, 0, 0),
        (1,) * 6 + (0, 0),
        (2,) + (1,) * 7,
        (2, 1, 1, 1, 1, 1, 1, 2),
        (3,) + (1,) * 7,
    ]:
        result.append(study(weights))
    return result
