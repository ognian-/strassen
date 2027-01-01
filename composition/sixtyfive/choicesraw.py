"""Projection upper and embedded one-hot lower at a single doubtful OR."""

from ._write import emit
from .choicesends import game


def trial(num, t, upper):
    words = []
    for p in (3, 5, 6, 9, 10, 12):
        for v in (0, 1, 2, 3) if upper else (1, 2, 4, 8):
            y = int(bool(v & 3))
            cost = num - t if y else t
            if cost <= 2:
                words.append((p + 16 * v, int(p == 6 or p == 9 and not y), 2 - cost))
    bills = []
    for limits in [(9, 9, 9), (10, 10, 10), (11, 11, 11), (12, 12, 12), (13, 13, 13)]:
        T, n = game(words, limits, 6 if upper else 8)
        bills.append([limits, n, T is not None])
        if T is not None:
            break
    print(num, t, upper, limits[-1], len(words), flush=True)
    for extra in range(6, limits[-1]):
        d = [limits[0], limits[0], extra]
        T, n = game(words, d, 6 if upper else 8)
        bills.append([d, n, T is not None])
        if T is not None:
            break
    return [num, t, upper, bills]


def run():
    return [
        trial(n, t, u)
        for n, t in [(2, 0), (1, 0), (1, 1), (0, 0)]
        for u in (True, False)
    ]


if __name__ == "__main__":
    emit(run)
