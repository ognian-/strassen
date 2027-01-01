"""Vary only the fees of a repeated length-97 template."""

from ..sixtyone.choicestriples import Q, Random, basis, step
from ._write import emit


def columns(table, n):
    labels = list(range(n))
    cols = [[0] * n for _ in range(97)]
    for j in range(len(table) - 1, -1, -1):
        labels = [labels[k] for k in table[j]]
        v = cols[j % 97]
        for i, k in enumerate(labels):
            v[k] += 1 + (i % 3 == 0)
        if len(set(labels)) == 1:
            for a, r in enumerate(cols):
                r[labels[0]] += 4 * (n // 3) * ((j + 96 - a) // 97)
            break
    assert all(
        sum(r) == 4 * (n // 3) * ((len(table) + 96 - j) // 97)
        for j, r in enumerate(cols)
    )
    return cols


def version(q, fees, cap):
    x = [0] * (3 * q)
    table = []
    goal = len(x) - 2 * q // 3
    peaks = []
    total = 0
    for i in range(cap):
        f = fees[i % 97]
        x, order = step(x, f)
        table.append(order)
        total += f
        if sum(u % Q != 0 for u in x) < goal:
            continue
        cols = columns(table, len(x))
        rank = basis(cols)
        peaks.append([i + 1, rank])
        if rank == goal:
            y, h = step(x, 1)
            assert all(h[j] == j for j, v in enumerate(x) if v % Q)
            assert sum(x) == 4 * q * total
            print(q, i + 1, rank, flush=True)
            return [q, peaks, total, x, y]
    print(q, peaks[-5:], flush=True)
    return [q, peaks, None]


def run():
    rng = Random(6147)
    fees = [rng.randrange(Q // 64, 3 * Q // 64) for _ in range(97)]
    return {
        "word": fees,
        "unit": Q,
        "rows": [version(q, fees, 23000) for q in (11, 12)],
    }


if __name__ == "__main__":
    emit(run)
