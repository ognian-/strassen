"""Recover a literal rankless directory using selected word reads and a public total."""

from functools import cache
from itertools import chain
from math import comb
from struct import pack

from ..fiftyfive.sloperefit import limits
from ..fiftyfour._passages import family, rank
from ..fiftyfour.common import past


def descriptors(P):
    words = 0
    data = bytearray()
    for h, u, v, k in P:
        data.extend(pack("<HB", words, 16 * u + v))
        words += (h * (u + v) + 22 * k + 63) // 64
    return bytes(data), words


@cache
def possible(d, h, w):
    if w is None:
        return any(
            possible(d, h, u * 16 + v) for u in range(1, 13) for v in range(1, 13)
        )
    u, v = divmod(w, 16)
    return bool(limits(h, u + v, v, d))


def infer(L, data, end, mask):
    a, b, n, k = L

    def read(i, size):
        if all(mask >> (j // 8) & 1 for j in range(i, i + size)):
            return int.from_bytes(data[i : i + size], "little")

    offsets = [0] + [read(3 * j, 2) for j in range(1, k)] + [end]

    def allow(j, h):
        x, y = offsets[j : j + 2]
        return x is None or y is None or possible(y - x, h, read(3 * j + 2, 1))

    row = [tuple(h for h in (a, b) if allow(j, h)) for j in range(k - 1)]
    longs = sum(x == (b,) for x in row)
    free = row.count((a, b))
    feasible = [
        r - longs
        for r, _ in family(*L)
        if longs <= r <= longs + free and allow(k - 1, n - (k - 1 - r) * a - r * b)
    ]
    assert feasible
    unique = free == 0 or feasible == [0] or feasible == [free]
    if unique:
        row = [t if len(t) == 1 else (b if feasible[0] else a,) for t in row]
    return row, free, feasible


def solve(a, b, P):
    n = sum(z[0] for z in P)
    k = len(P)
    assert a < b and 1 < k <= 48
    data, end = descriptors(P)
    W = (len(data) + 7) // 8
    L = a, b, n, k
    q = sum(int(z[0] == b) for z in P[:-1])
    totals = [r for r, z in family(*L)]

    def bits(i, length):
        return sum(1 << j for j in range(i // 8, (i + length - 1) // 8 + 1))

    def needed(j, h):
        x = int.from_bytes(data[3 * j : 3 * j + 2], "little")
        y = end if j + 1 == k else int.from_bytes(data[3 * j + 3 : 3 * j + 5], "little")
        if possible(y - x, h, data[3 * j + 2]):
            return None
        return (
            (bits(3 * j, 2) if j else 0)
            | (bits(3 * j + 3, 2) if j + 1 < k else 0)
            | (bits(3 * j + 2, 1) if possible(y - x, h, None) else 0)
        )

    def union(js):
        out = 0
        for w in js:
            if w is None:
                return
            out |= w
        return out

    parts = [needed(j, b if h == a else a) for j, (h, *_) in enumerate(P[:-1])]

    def global_mask(short):
        return union(
            chain(
                (w for w, (h, *_) in zip(parts, P, strict=False) if short == (h == a)),
                (
                    needed(k - 1, n - (k - 1 - r) * a - r * b)
                    for r in totals
                    if r != q and short == (r < q)
                ),
            )
        )

    X = global_mask(True)
    Y = global_mask(False)

    def smallest(xs):
        return min(
            (x for x in xs if x is not None),
            key=lambda x: (x.bit_count(), x),
            default=None,
        )

    def verify(j, m):
        if m is None:
            return
        t, _, _ = infer(L, data, end, m)
        assert all(t[i] == (P[i][0],) for i in range(j))

    masks = []
    for j in range(k):
        m = smallest([X, Y, union(parts[:j])])
        verify(j, m)
        masks.append(m)
    exact = masks[-1]
    result = {
        "lengths": L,
        "body_words": end,
        "directory": data.hex(),
        "raw_words": W,
        "masks": masks,
        "totals": totals,
    }
    if exact is None:
        row, _, opts = infer(L, data, end, (1 << W) - 1)
        assert any(len(t) > 1 for t in row)
        result["open"] = opts
        return result
    row, free, opts = infer(L, data, end, exact)
    h = [v[0] for v in row]
    h.append(n - sum(h))
    assert h == [r[0] for r in P]
    t = exact.bit_count()
    size, rb, _ = rank(a, b, n, P)
    rs = (rb + 7) // 8
    setup = W.bit_length() + (comb(W, t) - 1).bit_length()
    run = []
    for order in (range(W), range(W - 1, -1, -1)):
        mask = 0
        for i in order:
            if all(len(x) == 1 for x in infer(L, data, end, mask)[0]):
                break
            mask |= 1 << i
        run.append(mask.bit_count())
    assert len(opts) == 1 and opts[0] in (0, free)
    result["access"] = [
        size,
        rb,
        rs,
        (3 * k % 8 + rs + 7) // 8 if rs else 0,
        t,
        setup,
        free,
        *run,
    ]
    return result


def trials():
    old = past(54, "pascalstates")["files"]
    new = past(55, "sloperefit")["files"]
    for A, B in zip(old, new, strict=True):
        M = A["models"]["pair.select"]
        yield [
            (*M["lengths"], [r[1:] for r in M["blocks"]]),
            *[
                (a, b, [[h, u, v, c] for h, q, u, v, c in plan])
                for a, b, plan in (row["plan"] for row in B["fits"][1::2])
            ],
        ]


def run(times, inputs):
    result = [[solve(*plan) for plan in file] for file in trials()]
    possible.cache_clear()
    return result
