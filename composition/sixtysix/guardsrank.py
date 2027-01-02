"""One erasure and signed rank in a connected four-column Strassen gallery."""

from functools import cache
from itertools import combinations, product
from math import gcd

from ..fiftynine.gocstep import I, purchase
from ._write import emit


@cache
def block(i, j, sign):
    out = []
    for row in purchase(I, I):
        R = [0] * 64
        for p, q in product(range(4), repeat=2):
            u, v = (i, j)[p % 2], (i, j)[q // 2]
            R[(4 * (p // 2) + u) * 8 + 2 * v + q % 2] = row[p * 4 + q] * (
                -1 if sign and ((u == 0) != (v == 0)) else 1
            )
        out.append(tuple(R))
    return out


def add(B, rows):
    A = dict(B)
    for v in rows:
        x = v
        while any(x):
            j = next(i for i, t in enumerate(x) if t)
            if j not in A:
                A[j] = x
                break
            a, b = x[j], A[j][j]
            t = [u * b - w * a for u, w in zip(x, A[j])]
            c = gcd(*t) or 1
            x = tuple(e // c for e in t)
    return A


def walk(w):
    x = list(range(4))
    z = set()
    ok = True
    for t in map(int, w):
        ok &= x[t] < x[t + 1]
        x[t], x[t + 1] = x[t + 1], x[t]
        z.add(tuple(x[:2]))
        z.add(tuple(x[2:]))
    return tuple(x), tuple(sorted(z)), ok


def run():
    # Keep one physical opening loss in each comparison.
    records = []
    for sign, frame in ((False, False), (True, True), (True, False)):
        seed = block(0, 1, frame) + block(2, 3, frame)
        for loss in (-1, 0, 9):
            old = add({}, [row for i, row in enumerate(seed) if loss != i])

            @cache
            def span(pairs, old=old, sign=sign):
                if not pairs:
                    return old
                i, j = pairs[-1]
                return add(span(pairs[:-1]), block(i, j, sign))

            @cache
            def bill(w, span=span, old=old):
                return len(span(walk(w)[1])) - len(old)

            raw = []
            for depth in range(3):
                for w in product("012", repeat=depth):
                    for left, right in [("010", "101"), ("121", "212")]:
                        W = "".join(w)
                        V, U = W + left, W + right
                        x, _, a = walk(V)
                        y, _, b = walk(U)
                        assert x == y and a == b
                        raw.append([W, left, a, bill(W), bill(V), bill(U)])
            records.append([sign, frame, loss, raw])
    bits = [(1 << i) | (1 << j) for i, j in combinations(range(4), 2)]

    def color(w):
        return ((w >> 1) & 1) ^ (((w >> 2) & 1) * 2) ^ (((w >> 3) & 1) * 3)

    assert all(color(v) != color(v ^ i) for v in range(16) for i in bits)
    return {"visits": records, "colors": [color(v) for v in range(16)]}


if __name__ == "__main__":
    emit(run)
