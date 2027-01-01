"""Attenuation, anonymous grants and a live dormant-slot calendar."""

from fractions import Fraction as Q
from math import exp, log

from ._write import emit
from .renewal_clients import read


def green():
    records = read("campaign61/renewal_references")["green"]
    L = Q(records["direct"])
    floor = Q(records["min_reference"])
    assert floor == Q(1, 40)
    eps = min(floor / 5000, 1 / (6200 * L))
    bits = next(i for i in range(100) if Q(1, 2**i) < eps)
    s = Q(5, 9)
    margin = min((2 * s - 1) / 8, (4 - 7 * s) / 8)
    assert margin == Q(1, 72)

    def pilots(g, r):
        return g, g * r, g * (1 - r) * s

    def names(g, r):
        a, b, c = pilots(g, r)
        return [[a, b], [a, c], [c, b]]

    closest = names(Q(1, 2), Q(1, 3))[1], names(Q(37, 72), Q(1, 3))[0]
    other = names(Q(1), Q(1, 8))[2], names(Q(1, 2), Q(1, 4))[0]
    for x, y in [closest, other]:
        assert max(abs(u - v) for u, v in zip(x, y, strict=True)) == margin
    checks = 0
    for *_, v, t, m in records["bins"]:
        v, t, m = map(Q, (v, t, m))
        assert 0 < t <= v and 0 < m <= v
        for g in (Q(1, 2), Q(4, 5), Q(1)):
            for rho in (Q(1, 8), Q(2, 9), Q(1, 3)):
                y = g * (t + rho * (m - t))
                for i, (high, low) in enumerate(names(g, rho)):
                    a, b = high, low
                    if high < Q(1, 2):
                        a = low + high / s
                    elif low > high / 3:
                        b = high - low / s
                    assert (a, b) == (g, g * rho)
                    assert t + (y - a * t) / b == m
                    checks += 1
    # A clipped after the gain independently of Y and B. Erase C.
    clipped = []
    for g in (Q(4, 5), Q(9, 10)):
        rho = Q(1, 5) / g
        clipped.append([str(g), str(rho), str(min(Q(3, 4), g)), str(g * rho)])
    assert clipped[0][2:] == clipped[1][2:]
    return {
        "minimum": str(margin),
        "price": bits,
        "epsilon": str(eps),
        "clip": clipped,
        "replays": checks,
    }


def groups():
    # Normalized hazard with one unnamed loss at size .10.
    c = Q(1, 9)
    lo, hi = 0, 10
    for _ in range(48):
        x = (lo + hi) / 2
        if exp(-x) * (1 + x) > c:
            lo = x
        else:
            hi = x
    lam = (lo + hi) / 2
    assert (1 + lam + lam**2) * exp(-lam) < 1
    rows = []
    for d in (16, 12):
        t = Q(d - 1, d)
        p = t**52
        q = (26 * t**27 + t**702) / 27
        # The sender stops at its first returned pass. The adverse deletion
        # keeps all possible passes under A, removes one pass under B.
        for n in range(1, 3000):
            a = 1 - (1 - p) ** n
            b = (1 - q) ** n + n * q * (1 - q) ** (n - 1)
            if a <= Q(1, 10) and b <= Q(1, 10):
                rows.append([d, n, float(a), float(b)])
                break
            if a > Q(1, 10):
                rows.append([d, None, n - 1, float(a), float(b)])
                break
    return {"clean": log(9), "erased": lam, "stopping": rows}


def dormant():
    H = read("campaign61/renewal_pairs")
    q = []
    for cap, (first, next_) in enumerate([(1, 2), (4, 3), (13, 14), (13, 22)], 1):
        table = H["tables"][cap - 1]["none"]
        bounds = [
            min(z + 78 * t[j] for t in table["front"] for z in [t[2]]) for j in (0, 1)
        ]
        rows = []
        for i, k in enumerate([first, next_]):
            names, cost, bills = H["orders"][k]
            modes = [set(names[z::3]) for z in range(3)]
            assert all(len(s) <= cap for s in modes)
            active = [
                (sorted((modes[u] & modes[w]) - modes[v]), v)
                for (u, v, w), *rest in bills
            ]
            assert all(
                len(t) <= 1 and (not t or (i == 0 and j == 2)) for t, j in active
            )
            bill = cost + 78 * len(set(names))
            assert bounds[i] == 2 * bill
            rows.append([k, bill, active])
        q.append(rows)
    return q


def run():
    return {"green": green(), "flags": groups(), "calendar": dormant()}


if __name__ == "__main__":
    emit(run)
