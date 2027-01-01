"""Fixed versus reactive sections on a tower of finite residue circles."""

from cmath import exp
from itertools import product
from math import ceil, pi, sin, sqrt

from ._write import emit


def amplitudes(p, section):
    z = exp(2j * pi / p)
    v = [z**a for a in section]
    s = sum(v)
    out = [s]
    for x in v:
        s += x * (z - 1)
        out.append(s)
    return [abs(x) / len(v) for x in out[:-1]]


def envelope(p, n, k):
    radius = (n + k - 1) // (2 * k)
    centers = [i * n // k for i in range(k)]
    best = [min(min(abs(c - i), n - abs(c - i)) for i in centers) for c in range(n)]
    assert max(best) == radius
    return sqrt(max(0, 1 - 4 * sin(pi / p) ** 2 * radius * (n - radius) / n**2))


def cover(costs, n, k):
    mask = (1 << n) - 1
    s = {0: 1}
    for _ in range(k):
        t = s.copy()
        for u, a in s.items():
            for v, b in costs.items():
                t[u | v] = max(t.get(u | v, -1), min(a, b))
        s = t
    return s.get(mask, -1)


def compare(p, n):
    costs = {}
    for w in product(range(p), repeat=n):
        v = amplitudes(p, w)
        for t in v:
            a = sum(1 << j for j, z in enumerate(v) if z >= t - 1e-10)
            costs[a] = max(costs.get(a, -1), t)
    best = []
    for k in range(1, n + 1):
        m = cover(costs, n, k)
        assert abs(m - envelope(p, n, k)) < 1e-9
        best.append(round(m, 10))
    return best


def run():
    data = {}
    for p, n in [(2, 1), (2, 2), (2, 4), (2, 8), (3, 2), (3, 6), (5, 4)]:
        data[f"{p}/{n}"] = [p**n, compare(p, n)]
    return {
        "menus": data,
        "radius": [
            [n, k, ceil(n / k) // 2]
            for n in (1, 2, 4, 8, 16, 32, 64)
            for k in range(1, n + 1)
        ],
    }


if __name__ == "__main__":
    emit(run)
