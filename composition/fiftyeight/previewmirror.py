"""Complementary integer switch schedules and a fresh full-power test."""

import numpy as np

from ..fiftyseven import markcarry, marktails, reflected
from ..fiftysix.switchdegree import degree, reducible, values


def paired(k):
    s = 0
    w = []
    for i in range(k):
        m = 1 << max(i + 2, 3)
        w.append(
            next(
                x
                for x in sorted(marktails.menu(k - i))
                if (s + (x << i) - (2 << i) + 1) % m == 0
            )
        )
        s += w[-1] << i
    return w


def audit(k):
    w = paired(k)
    pairs = [marktails.menu(t)[x] for t, x in enumerate(reversed(w), 1)]
    raw = values(w)
    plus = values(w, k + 1)
    f = degree(raw)
    g = degree(np.argsort(raw))
    q = degree(plus)
    d = k - markcarry.gap(k)
    assert d <= min(f, g) <= max(f, g) <= k - 3
    assert q <= k - 2
    if k % 4 == 1:
        assert (f, g, q) == (k - 3, k - 3, k - 2)
    assert (raw[::-1] + raw == (1 << k) - 1).all()
    if k <= 9:
        p = next(j for j in range(1, g + 1) if reducible(plus, j)[0])
        assert marktails.replay(w, p)[0] == pairs
    else:
        p = None
    return [k, d, w, pairs, f, g, q, p]


def harmonic(word, power):
    k = len(word)
    m = 4 ** (power * k)
    zx, zy = m, 0
    a, b, c, d = -2 * k * m, 0, 0, 0
    for bit in word:
        x, y = zx, zy
        for _ in range(power):
            zx, zy = (zx - 15 * zy) // 4, (zx + zy) // 4
        a += 2 * (x if bit else zx)
        b += 2 * (y if bit else zy)
        c += 2 * (x - zx)
        d += 2 * (y - zy)
    return [a, b, c, d], norm([a, b, c, d])


def norm(v):
    a, b, c, d = v
    return [a * a + 15 * b * b + c * c + 15 * d * d, 2 * (b * c - a * d)]


def fibre(k):
    count, diag, states, work = reflected.joins(k)
    mask, path = reflected.tied(k)
    assert count and path
    p = reflected.check(k, path)
    x, y = reflected.select(k, path)
    assert p["x"] != p["y"]
    a, u = harmonic(x, 1)
    b, v = harmonic(y, 1)
    _e, w = harmonic(x, 2)
    _f, t = harmonic(y, 2)
    assert (a, u) == reflected.exact(k, x) and (b, v) == reflected.exact(k, y)
    assert u == v and a != b and w != t
    loss = norm([i - j for i, j in zip(a, b, strict=True)])
    assert loss[0] > 0 and loss[0] ** 2 > 15 * loss[1] ** 2
    return {
        "k": k,
        "pairs": str(count),
        "diag": str(diag),
        "middle": states,
        "visits": work,
        "forced": mask.bit_count(),
        "walks": p,
        "vector": [a, b],
        "power": u,
        "second": [w, t],
        "four_loss": loss,
    }


def run(times, inputs):
    return {
        "switches": [audit(k) for k in range(5, 16)],
        "new": fibre(181),
        "prior": fibre(5),
    }
