"""Reissue exactly on a live location. Keep a physical closure for the third loop."""

from functools import cache

from ..sixtyone import movement_keep as k
from ._write import emit


def price(e, t):
    @cache
    def high(x):
        if len(x) == 1:
            return (2 * x[0] - 1) * (t + 1)
        yes = tuple(sorted([x[-1], *(a - 1 for a in x[:-1] if a > 1)]))
        no = tuple(sorted([*x[:-1], *([x[-1] - 1] if x[-1] > 1 else [])]))
        return 1 + max(high(yes), high(no))

    result = high((e + 1,) * 8)
    assert result == max(8 * e + 8 + t, e + 7 + (2 * e + 1) * (1 + t))
    return result


def third(q):
    def power(v):
        return ("aa" if v >= 0 else "AA") * abs(v)

    tail = power(q) + "bb" + power(-q)
    rows = []
    for suffix in ("", "ba"):
        det = [abs(2 - k.p.tr(k.p.matrix(w + tail + suffix))) for w in ("aabb", "bbaa")]
        rows.append(det)
    assert rows[0] == [8 * (2 * q * q + t * 2 * q + 1) for t in (-1, 1)]
    assert all(v % 2 for v in rows[1])
    return [q, *rows]


def run():
    data = list(k.p.records())
    rows = []
    for j in range(8):
        v = [r[2 * ((j + 1) % 8)] for a, b, r in data if b == j]
        assert sorted(v) == [6, 7, 8, 10]
        rows.append(v)
    menu = k.columns(k.p.quartet())
    return {
        "pilot": rows,
        "prices": [[price(e, t) for t in range(7)] for e in range(9)],
        "loops": [third(q) for q in range(-7, 8)],
        "payment": [menu[2], menu[4]],
    }


if __name__ == "__main__":
    emit(run)
