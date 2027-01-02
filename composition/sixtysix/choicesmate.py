"""One-date comparisons with a separate cap on every reception."""

from itertools import product

from ..sixtyfive.choicesboth import need
from ..sixtyfive.choicesends import game
from ._write import emit


def trial(c, d, a, b):
    rates = {
        v: (c - a if v & 3 else a) + (d - b if v & 12 else b)
        for v in range(1, 16)
        if v.bit_count() <= 2
    }
    u = min(rates.values())
    out = []
    for l in range(3 - u):
        words = [
            (v + 16 * p, int(p and not (v & 3 and v & 12)), 2 - k - l)
            for v, k in rates.items()
            if k + l <= 2
            for p in (0, 1)
        ]
        for t in range(2, 7):
            h = need(c, d) + t - (3 - u + l)
            ok, n = game(words, [h] * 3, 5)
            if ok is not None:
                out.append([l, t, n, ok])
                break
        else:
            raise AssertionError
    return [c, d, a, b, out]


def run():
    data = []
    for c in range(6):
        for d in range(c, 6):
            rows = [trial(c, d, a, b) for a, b in product(range(c + 1), range(d + 1))]
            cap = max(t for *_, r in rows for l, t, n, Q in r)
            print(c, d, cap, flush=True)
            data.extend(rows)
    return data


if __name__ == "__main__":
    emit(run)
