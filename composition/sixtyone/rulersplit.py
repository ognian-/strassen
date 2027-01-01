"""Weighted coefficient lifting by monic reduction in two of four binary pairs."""

from .calibrations import save
from .ruler import mix, prod


def mon(i, k):
    return {(i,) * k: 1}


def reduce_pair(U, D, labels=(0, 2)):
    # Divide by x_0^D - y_0^D first, x_1^D - y_1^D second.
    pair = []
    for i in labels:
        quot = []
        rem = []
        for key, v in U.items():
            while key.count(i) >= D:
                p = key.index(i)
                t = key[:p] + key[p + D :]
                quot.append((v, {t: 1}))
                key = tuple(sorted(t + (i + 1,) * D))
            rem.append((v, {key: 1}))
        pair.append(mix(quot))
        U = mix(rem)
    return pair, U


def case(d, D, signal, syzygy):
    r, ell = divmod(d, D)
    assert r >= 2 and (r >= 3 or not syzygy)
    f, b = (mix([(1, mon(i, D)), (-1, mon(i + 1, D))]) for i in (0, 2))
    g = mix([(1, mon(0, d - D)), (-2, mon(1, d - D))])
    visible = mix([(1, b), (signal, f)])
    C = prod(*([f] * (r - 2)), visible, mon(1, ell))
    h = mix([(1, g), (1, C)])
    assert all(len(key) == d - D for key in h)
    if not signal:
        # The eliminated numerator f*h-F is zero modulo the other pair ideals.
        assert not reduce_pair(prod(f, C), D, labels=(2,))[1]
        assert all(t.count(2) or t.count(3) for t in C)
    prev = g
    sizes = []
    tail = {}
    for j in range(1, r + 1):
        wanted = mix([(-1, prev), (j == 1, h)])
        (u, v), tail = reduce_pair(wanted, D)
        if j == 1 and syzygy:
            a = mon(3, d - 3 * D)
            u = mix([(1, u), (syzygy, prod(a, b))])
            v = mix([(1, v), (-syzygy, prod(a, f))])
        assert wanted == mix([(1, prod(f, u)), (1, prod(b, v)), (1, tail)])
        assert all(len(k) == d - j * D - D for k in (*u, *v))
        assert not tail or j == r
        sizes.append([len(u), len(v)])
        prev = u
    assert not prev and tail == mix([((-1) ** (r - 1) * signal, mon(1, ell))])
    return {
        "d": d,
        "weight": D,
        "signal": signal,
        "change": syzygy,
        "sizes": sizes,
        "last": sum(tail.values()),
    }


def run():
    return [
        case(d, D, u, v)
        for d, D in (
            (4, 2),
            (5, 2),
            (6, 2),
            (11, 3),
            (16, 4),
            (33, 3),
            (33, 5),
            (33, 8),
            (33, 12),
            (33, 16),
        )
        for u in (0, 1)
        for v in ([0, 3] if d >= 3 * D else [0])
    ]


if __name__ == "__main__":
    save(run())
