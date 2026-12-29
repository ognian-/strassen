"""A common admissible error report for every five fixed real origins."""

from itertools import combinations_with_replacement, product
from math import ceil, comb

from .logturns import Q, S, X, calibration, tail, tone, waves

M = 704
FINE = 2 * M
STEPS = (
    0,
    *(s * t for t in (115, 150, 220, 310, 450, 650, 900, 1300) for s in (-1, 1)),
)


def bound():
    """Error when retaining one term of U and three of V on the indicated pair."""
    a = 9 * X**10
    q = Q(13, 10)
    r = 0
    for k in range(1, 25):
        x = tone(33, k) * tone(55, k)
        y = tone(6, k) * tone(10, k)
        u = (x - y) * X ** (k - 1) / (k * a)
        v = -(x + y) * X ** (k - 1) / 2
        if k <= 11:
            assert u == int(k == 11)
        if k <= 3:
            assert v == (-1, -X, 2 * X**2)[k - 1]
        r += abs(u) * ((k > 11) + (k * a * q) ** 2 / 8)
        r += q * abs(v) * ((k > 3) + (k * a * q) ** 2 / 24)
    r += (2 / a + q) * (1 + (a * q) ** 2) * tail()
    assert r + Q(10, S) < Q(8, 9) - Q(8879, 10000)
    return r


def bad(t, d):
    u = waves(t, d, 11, True)
    v = -128 * waves(t, d, 1, False) - 8 * waves(t, d, 2, False) + waves(t, d, 3, False)
    return u * 128000, v


def masks():
    # A bit is one iff this explicit phase pair suffices throughout the cell.
    full = (1 << M) - 1
    reserved = [bad(k, M) for k in range(M)]
    samples = [[bad(4 * k + i, 4 * M) for k in range(M)] for i in (1, 3)]
    result = [0] * FINE
    count = 0
    for q in STEPS:
        lim = 8879 * S * 128000 // 10000
        margin = ceil((11 + Q(6 * abs(q), 5000)) * Q(22, 7 * FINE) * S * 128000)
        anchor = sum(
            1 << k for k, (u, v) in enumerate(reserved) if abs(u + q * v) < lim
        )
        count += anchor.bit_count()
        for i, col in enumerate(samples):
            block = sum(
                1 << k for k, (u, v) in enumerate(col) if abs(u + q * v) + margin < lim
            )
            x = block | block << M
            for j in range(M):
                h = 2 * j + i
                result[h] = (result[h] << M) | (anchor & (x >> j) & full)
    return result, count


def exclusion(B, start=44):
    layers = [B]
    while len(layers[-1]) > start:
        v = layers[-1]
        assert len(v) % 2 == 0
        layers.append([u & w for u, w in zip(v[::2], v[1::2], strict=True)])
    layers.reverse()
    assert len(layers[0]) == start
    stats = [[len(v), 0, 0] for v in layers]

    def visit(i, a, b, c, d):
        W = layers[i]
        stat = stats[i]
        stat[1] += 1
        if W[a] & W[b] & W[c] & W[d]:
            return
        stat[2] += 1
        if i + 1 == len(stats):
            raise ValueError((len(W), a, b, c, d))
        for aa, bb, cc, dd in product((0, 1), repeat=4):
            w, x, y, z = 2 * a + aa, 2 * b + bb, 2 * c + cc, 2 * d + dd
            if w <= x <= y <= z:
                visit(i + 1, w, x, y, z)

    for t in combinations_with_replacement(range(start), 4):
        visit(0, *t)
    assert stats[0][1] == comb(start + 3, 4)
    return stats


def run(times, inputs):
    calibration()
    residual = bound()
    B, n = masks()
    return {
        "midpoints": M,
        "thousandths": STEPS,
        "tail": residual,
        "anchor": n,
        "tests": exclusion(B),
    }
