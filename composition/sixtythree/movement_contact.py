"""One unreliable comparison and a calibrated receipt boundary."""

from functools import cache
from itertools import pairwise

from ..fiftyseven.movement import read
from ..sixty.movement_display import MS
from ._write import emit


def cut(l, c, r, q):
    # Old incorrect answers leave the two outer groups one lie behind.
    a, b, d = min(q, l), min(max(q - l, 0), c), max(0, q - l - c)
    assert 0 <= a <= l and 0 <= b <= c and 0 <= d <= r
    return (a, b, c - b + d), (l - a + b, c - b, r - d)


@cache
def win(l, c, r, t):
    n = l + c + r
    if n + c * t > 1 << t:
        return -1
    if n <= 1 or not c:
        return n // 2
    if l > r:
        z = win(r, c, l, t)
        return n - z if z >= 0 else -1
    half = 1 << (t - 1)

    def mass(q):
        return q + c + (t - 2) * min(max(q - l, 0), c)

    a, b = 0, n + 1
    while a < b:
        mid = (a + b) // 2
        if mass(mid) < n + t * c - half:
            a = mid + 1
        else:
            b = mid
    high = n
    while high >= a and mass(high) > half:
        high -= 1
    for q in sorted(range(a, high + 1), key=lambda q: abs(2 * q - n)):
        left, right = cut(l, c, r, q)
        if win(*left, t - 1) >= 0 and win(*right, t - 1) >= 0:
            return q
    return -1


def price(t):
    cap = (1 << t) // (t + 1)
    n = next(n for n in range(cap, 0, -1) if win(0, n, 0, t) >= 0)
    # Independent replays at every bin and every lie time, including no lie.
    for i in range(n):
        for bad in range(t + 1):
            live = [(j, 0) for j in range(n)]
            for step in range(t):
                if len(live) == 1:
                    break
                clean = [k for k, (_, v) in enumerate(live) if not v]
                a = clean[0] if clean else 0
                b = len(clean)
                assert clean == list(range(a, a + b))
                q = win(a, b, len(live) - a - b, t - step)
                assert 0 <= q <= len(live)
                yes = (i in {x for x, v in live[:q]}) ^ (bad == step)
                live = [
                    (x, e)
                    for j, (x, v) in enumerate(live)
                    if (e := v + ((j < q) != yes)) <= 1
                ]
            assert live[0][0] == i and len(live) == 1
    return [t, n, cap, win(0, n, 0, t), 1 + t // 3]


def legal(fees, h, z):
    # lattice of upper-bin boundaries z + hZ. Ties rise.
    mask = sum(1 << j for j, (x, y) in enumerate(fees) if (x - z) // h != (y - z) // h)
    return (mask & 21).bit_count() >= 2


def ranges(fees, h):
    nodes = sorted({0, h, *(x % h for pair in fees[::2][:3] for x in pair)})
    good = []
    for a, b in pairwise(nodes):
        if legal(fees, h, b):
            if good and good[-1][1] == a:
                good[-1][1] = b
            else:
                good.append([a, b])
    if len(good) > 1 and good[0][0] == 0 and good[-1][1] == h:
        good[0][0] = good.pop()[0] - h
    return good


def receipts():
    old = read("movement_receipts", 62)
    fees = old["fees"]
    assert fees[4][0] == fees[2][0] == 100 * MS
    # Preserve the physical optima with both delayed-response conventions.
    for law, masks, _ in old["prices"]:
        assert sorted(masks) == [5, 17, 20] and law in ("commit", "prepaid")
    table = []
    for t in range(1, 602):
        h = t * MS
        good = ranges(fees, h)
        oldwin = legal(fees, h, h // 2)
        assert oldwin == any(
            a < h // 2 + i * h <= b for a, b in good for i in (-1, 0, 1)
        )
        assert good and (t < 101 or good == [[fees[4][1], fees[4][0]]])
        table.append((t, oldwin, good))
    optimum = fees[2][0] - fees[2][1]
    full = [
        t
        for t, _, good in table
        if t * MS > optimum and max(b - a for a, b in good) == optimum
    ]
    assert full and max(t for t, ok, _ in table if ok) == 200
    return {
        "selected": [
            table[t - 1] for t in (6, 7, 10, 12, 13, 50, 59, 61, 100, 200, 201, 601)
        ],
        "width": optimum,
        "full": full,
        "earlier": old["earlier"],
        "one": fees[4][0] - fees[4][1],
    }


def run():
    return {"one_lie": [price(t) for t in range(13)], "offsets": receipts()}


if __name__ == "__main__":
    emit(run)
