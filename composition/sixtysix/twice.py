"""Exceptional restrictions of two compatible divisor classes at an A3 point."""

from itertools import product

from ._write import emit


def restrict(a):
    x, u, v = a
    return x, 2 * x + u + v, u, v


def correction(a, b):
    x, y, u, v = restrict(a)
    r, s, h, k = restrict(b)
    ff = x * s + y * r - 2 * x * r
    qq = u * k + v * h
    return y * s + (u + v) * (h + k) - 2 * ff - 4 * qq


def run():
    basis = [(-1, 0, 0), (1, -1, -1), (0, 1, 0)]
    table = [[correction(a, b) for a in basis] for b in basis]
    assert table == [[0, 0, 0], [0, 0, 0], [0, 0, 2]]
    for x, u, v, r, h, k in product(range(-2, 3), repeat=6):
        assert correction((x, u, v), (r, h, k)) == 2 * (u - v) * (h - k)
    return {"restrictions": [restrict(a) for a in basis], "gram": table, "checks": 5**6}


if __name__ == "__main__":
    emit(run)
